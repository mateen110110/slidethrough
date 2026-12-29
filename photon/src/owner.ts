import { fileURLToPath } from "node:url";
import { Spectrum } from "@spectrum-ts/core";
import { imessage, fileCursorStore } from "@spectrum-ts/imessage";
import { execFileSync } from "node:child_process";

import { existsSync } from "node:fs";
import { loadEnvFile } from "node:process";

if (existsSync("../.relay/photon.env")) loadEnvFile("../.relay/photon.env");
const projectId = process.env.RELAY_PROJECT_ID ?? "";
const line = process.env.RELAY_ASSIGNED_LINE ?? "";
const recipient = process.env.RELAY_OWNER_PHONE ?? "";
const phone = /^\+1[0-9]{10}$/;
if (!/^[a-z0-9_-]{1,100}$/i.test(projectId) || !phone.test(line) ||
    !phone.test(recipient) || line===recipient) throw Error("Check SlideThrough configuration");
function lookup(...args:string[]) {
  const bytes = execFileSync(fileURLToPath(new URL("../node_modules/.bin/photon", import.meta.url)), [...args,"--project",projectId,"--json"],
    {env:{...process.env,DO_NOT_TRACK:"1"},stdio:["ignore","pipe","ignore"],timeout:20000});
  return JSON.parse(bytes.toString());
}
export async function connectOwner(live=false){
 const users=lookup("spectrum","users","list");
 const owner=users.find((u:any)=>u.meta?.project_owner && u.projectId===projectId);
 if(users.length!==1 || !owner || owner.assignedPhoneNumber!==line || owner.phoneNumber!==recipient) throw Error("assignment");
 const {projectSecret}=lookup("projects","secret");
 if(!projectSecret) throw Error("configuration");
 console.log("Verified project owner and shared line.");
 const app=await Spectrum({projectId,projectSecret,providers:[imessage.config(live?{cursorStore:fileCursorStore("../.relay/cursors.json")}: {})]});
 return {app,owner};
}
