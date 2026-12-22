import {connectOwner} from "./owner.js";
import {imessage} from "@spectrum-ts/imessage";
import {attachment} from "@spectrum-ts/core";
import {createInterface} from "node:readline";

function report(data:object) {
  process.stdout.write("RELAY "+JSON.stringify(data)+"\n");
}
// Multipart bubbles may expose a synthetic part ID instead of the sent GUID.
function bubble(target?:{id:string}) {
  return target && "parentId" in target && typeof target.parentId==="string" && target.parentId
    ? target.parentId : target?.id;
}
async function run(){
  const {app,owner}=await connectOwner(true);
  const dest=await imessage(app).space.create(owner.phoneNumber);
  if(dest.type!=="dm" || dest.id!=="any;-;"+owner.phoneNumber) throw Error();
  report({ready:true});
  const commands=createInterface({input:process.stdin,terminal:false});
  async function outbound(){
    for await(const line of commands){
      const job=JSON.parse(line);
      try {
        if(job.reaction){
          const original=await dest.getMessage(job.target);
          if(!original || original.id!==job.target || original.space.id!==dest.id) throw Error();
          const reaction=await original.react(job.reaction);
          report({ack:job.seq,id:reaction?.id||null});
          continue;
        }
        const body=job.data?attachment(Buffer.from(job.data,"base64"),{name:job.name,mimeType:job.mime}):job.text;
        const sent=await dest.send(body);
        report({ack:job.seq,id:sent?.id||null});
      } catch {report({ack:job.seq,id:null})}
    }
  }
  async function replies(){
    for await(const [space,msg] of app.messages){
      if(msg.direction!=="inbound" || !("type" in space) || space.type!=="dm" ||
         !msg.sender || !("service" in msg.sender) || msg.sender.service!=="iMessage" ||
         msg.sender.id!==owner.phoneNumber || !msg.id || ("isAutoReply" in msg && msg.isAutoReply))continue;
      if(msg.content.type==="reaction"){
        report({reply:msg.id,reaction:msg.content.emoji,parent:bubble(msg.content.target),stamp:msg.timestamp.getTime()});
        continue;
      }
      const content=msg.content.type==="reply"?msg.content.content:msg.content;
      const parent=msg.content.type==="reply"?bubble(msg.content.target):null;
      if(msg.content.type==="reply" && !parent)continue;
      if(content.type==="text")report({reply:msg.id,text:content.text,parent,stamp:msg.timestamp.getTime()});
    }
  }
  await Promise.race([outbound(),replies()]);
  await app.stop();
}
run().then(()=>process.exit(0)).catch(()=>process.exit(1));
