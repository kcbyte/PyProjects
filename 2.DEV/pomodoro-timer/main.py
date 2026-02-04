import eel
import time

eel.init('web')

global loop_flag
loop_flag = False

@eel.expose
def start_pomodoro(duration_minutes,seconds_remaining):
    global stop_flag
    stop_flag = False

    total_seconds: int = (duration_minutes * 60) + seconds_remaining

    for remaining in range(total_seconds, -1, -1):
        if stop_flag:
            #eel.update_timer(f'{duration_minutes:02d}:00')() # type: ignore
            break
        mins, secs = divmod(remaining, 60)
        eel.update_timer(f"{mins:02d}:{secs:02d}")() # type: ignore
        time.sleep(1)
    
    global loop_flag
    if loop_flag:
        eel.startBreak() # type: ignore

def start_break():
    global stop_flag
    stop_flag = False
    duration_minutes = 5
    total_seconds: int = duration_minutes * 60  
    for remaining in range(total_seconds, -1, -1):
        if stop_flag:
            #eel.update_timer(f'{duration_minutes:02d}:00')() # type: ignore
            break
        mins, secs = divmod(remaining, 60)
        eel.update_timer(f"{mins:02d}:{secs:02d}")() # type: ignore
        time.sleep(1)
    eel.startPomodoro() # type: ignore


@eel.expose
def stop_pomodoro():
    global stop_flag
    stop_flag = True

@eel.expose
def flip_loop_pomodoro_flag():
    global loop_flag
    loop_flag = not loop_flag

eel.start('index.html',mode='default', size=(300, 200))