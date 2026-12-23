/*

Ignobilmente rubato da

https://violinpanda.com/violin-tuner/

*/

const violinStrings = [
    { note: "G3", freq: 196.00, id: "string-G" },
    { note: "D4", freq: 293.66, id: "string-D" },
    { note: "A4", freq: 440.00, id: "string-A" },
    { note: "E5", freq: 659.26, id: "string-E" }
];

const noteElem = document.getElementById('note');
const freqElem = document.getElementById('detectedFreq');
const statusElem = document.getElementById('tuningStatus');
const startBtn = document.getElementById('startBtn');
const stopBtn = document.getElementById('stopBtn');

let audioContext = null;
let analyser = null;
let microphone = null;

startBtn.onclick = () => {
    startBtn.disabled = true;
    stopBtn.disabled = false;
    startTuner();
};

stopBtn.onclick = () => {
    stopBtn.disabled = true;
    startBtn.disabled = false;
    stopTuner();
};

function startTuner() {
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
        alert('getUserMedia not supported in your browser.');
        return;
    }

    audioContext = new (window.AudioContext || window.webkitAudioContext)();

    navigator.mediaDevices.getUserMedia({ audio: true }).then(stream => {
        microphone = audioContext.createMediaStreamSource(stream);
        analyser = audioContext.createAnalyser();
        analyser.fftSize = 2048;
        microphone.connect(analyser);
        detectPitch();
    }).catch(err => {
        alert('Microphone access denied or error: ' + err.message);
        startBtn.disabled = false;
        stopBtn.disabled = true;
    });
}

function stopTuner() {
    if (microphone) microphone.disconnect();
    if (analyser) analyser.disconnect();
    if (audioContext) audioContext.close();
    clearActiveStrings();
    noteElem.textContent = '--';
    freqElem.textContent = '-- Hz';
    statusElem.textContent = '';
    document.body.style.backgroundColor = '#ffffff'; // white default
}

function clearActiveStrings() {
    violinStrings.forEach(str => {
        let el = document.getElementById(str.id);
        if (el) el.classList.remove('active');
    });
}

function autoCorrelate(buffer, sampleRate) {
    let SIZE = buffer.length;
    let MAX_SAMPLES = Math.floor(SIZE / 2);
    let bestOffset = -1;
    let bestCorrelation = 0;
    let rms = 0;
    let foundGoodCorrelation = false;
    let correlations = new Array(MAX_SAMPLES);

    for (let i = 0; i < SIZE; i++) {
        let val = buffer[i];
        rms += val * val;
    }
    rms = Math.sqrt(rms / SIZE);
    if (rms < 0.01) return -1;

    let lastCorrelation = 1;
    for (let offset = 0; offset < MAX_SAMPLES; offset++) {
        let correlation = 0;

        for (let i = 0; i < MAX_SAMPLES; i++) {
            correlation += Math.abs(buffer[i] - buffer[i + offset]);
        }
        correlation = 1 - correlation / MAX_SAMPLES;
        correlations[offset] = correlation;
        if (correlation > 0.9 && correlation > lastCorrelation) {
            foundGoodCorrelation = true;
            if (correlation > bestCorrelation) {
                bestCorrelation = correlation;
                bestOffset = offset;
            }
        } else if (foundGoodCorrelation) {
            break;
        }
        lastCorrelation = correlation;
    }
    if (bestCorrelation > 0.01) {
        return sampleRate / bestOffset;
    }
    return -1;
}

function detectPitch() {
    let bufferLength = analyser.fftSize;
    let buffer = new Float32Array(bufferLength);

    function update() {
        analyser.getFloatTimeDomainData(buffer);

        let pitch = autoCorrelate(buffer, audioContext.sampleRate);

        if (pitch !== -1) {
            freqElem.textContent = pitch.toFixed(2) + " Hz";
            let closest = findClosestString(pitch);
            noteElem.textContent = closest.note;
            clearActiveStrings();
            let el = document.getElementById(closest.id);
            if (el) el.classList.add('active');

            let diff = pitch - closest.freq;

            if (Math.abs(diff) < 1.5) {
                statusElem.textContent = "🎯 In Tune!";
                statusElem.className = 'in-tune';
                document.body.style.backgroundColor = '#c8facc'; // light green
            } else if (Math.abs(diff) < 5) {
                statusElem.textContent = diff < 0 ? "⬇️ Tune Up" : "⬆️ Tune Down";
                statusElem.className = 'tune-near';
                document.body.style.backgroundColor = '#fff7bd'; // light yellow
            } else {
                statusElem.textContent = diff < 0 ? "⬇️ Tune Up" : "⬆️ Tune Down";
                statusElem.className = 'tune-off';
                document.body.style.backgroundColor = '#ffe5e5'; // light red
            }
        } else {
            freqElem.textContent = "-- Hz";
            noteElem.textContent = "--";
            statusElem.textContent = '';
            statusElem.className = '';
            document.body.style.backgroundColor = '#ffffff'; // white
        }
        requestAnimationFrame(update);
    }
    update();
}

function findClosestString(freq) {
    let minDiff = Infinity;
    let closestString = null;
    for (let i = 0; i < violinStrings.length; i++) {
        let diff = Math.abs(freq - violinStrings[i].freq);
        if (diff < minDiff) {
            minDiff = diff;
            closestString = violinStrings[i];
        }
    }
    return closestString;
}