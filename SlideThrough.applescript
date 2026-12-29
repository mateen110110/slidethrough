on run
    set rootFolder to do shell script "/usr/bin/dirname " & quoted form of (POSIX path of (path to me))
    set cmd to "cd " & quoted form of rootFolder & " && .relay/venv/bin/python relay_control.py"
    set page to "http://127.0.0.1:8766/"
    try
        set currentState to do shell script cmd
        set actionName to "Start / Restart"
        set pick to button returned of (display dialog currentState & return & return & "Restarting can take up to 90 seconds. Your forwarding settings stay the same." with title "SlideThrough" buttons {"Cancel", actionName, "Dashboard"} default button "Dashboard")
        if pick is actionName then
            with timeout of 180 seconds
                set resultText to do shell script cmd & " restart"
            end timeout
            display dialog resultText with title "SlideThrough" buttons {"Done", "Dashboard"} default button "Dashboard" cancel button "Done"
        end if
        open location page
    on error errText number errCode
        if errCode is not -128 then display dialog "SlideThrough could not open. Keep the app in its project folder and check Files and Folders permissions." with title "SlideThrough" buttons {"OK"}
    end try
end run
