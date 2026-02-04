let durationMinutes = 35;
let timerInterval;
let secondsRemaining = 0;

function selectDuration(minutes){
    durationMinutes = minutes;
    secondsRemaining = durationMinutes * 60;
    document.getElementById('start-screen').style.display = 'none';
    document.getElementById('timer-screen').style.display = 'block';
    document.getElementById("resume").style.display = 'none';
    document.getElementById("stop").style.display = 'inline-block';
    
    updateDisplay();

    document.getElementById('running-tomato-gif').style.display = 'none';
}

function updateDisplay(){
    let minutes = Math.floor(secondsRemaining/60);
    let seconds = secondsRemaining % 60;
    document.getElementById('timer').textContent = 
        `${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`;
}

function startPomodoro() {

    document.getElementById('running-tomato-gif').style.display = 'block';
    document.getElementById("timer").classList.add("animate-timer");
    document.querySelector("button[onclick='startPomodoro()']").disabled = true;
    eel.start_pomodoro(durationMinutes, secondsRemaining);
    
}

function loopPomodoro(){
    eel.flip_loop_Pomodoro_flag();
}

function resumePomodoro(){
    document.getElementById("resume").style.display = 'none';
    document.getElementById("stop").style.display = 'inline-block';
    document.getElementById('running-tomato-gif').style.display = 'block';
    document.getElementById("timer").classList.add("animate-timer");
    document.querySelector("button[onclick='startPomodoro()']").disabled = true;

    eel.start_pomodoro(durationMinutes, secondsRemaining);
}

function startBreak() {

    document.getElementById('running-tomato-gif').style.display = 'block';
    document.getElementById("timer").classList.add("animate-timer");
    document.querySelector("button[onclick='startPomodoro()']").disabled = true;
    
}

eel.expose(pausePomodoro)
function pausePomodoro(minutesremain,secondsremain){
    let durationMinutes = minutesremain
    let secondsRemaining = secondsremain
}

eel.expose(timerEnd)
function timerEnd(){
    alert("Time is UP!");
    document.getElementById('running-tomato-gif').style.display = 'none';
    document.getElementById("timer").classList.remove("animate-timer");
    document.querySelector("button[onclick='startPomodoro()']").disabled = false;
}

eel.expose(stopPomodoro)
function stopPomodoro(){

    document.getElementById("stop").style.display = 'none';
    document.getElementById("resume").style.display = 'inline-block';
    
    clearInterval(timerInterval);
    document.getElementById('running-tomato-gif').style.display = 'none';
    document.getElementById("timer").classList.remove("animate-timer");
    
    eel.stop_pomodoro();
}

function returnToStart(){
    stopPomodoro();
    
    document.getElementById('start-screen').style.display = 'block';
    document.getElementById('timer-screen').style.display = 'none';
    document.querySelector("button[onclick='startPomodoro()']").disabled = false;

}

eel.expose(update_timer);
function update_timer(timeStr) {
    const timerEl = document.getElementById('timer');
    timerEl.innerText = timeStr;

    if (timeStr === durationMinutes) {
        // Stop animation when reset
        timerEl.classList.remove("animate-timer");
        document.querySelector("button").disabled = false;
  }
}