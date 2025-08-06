let mediaRecorder;
let audioChunks = [];

function iniciarGrabacion() {
    alert("¡Por favor lea en voz alta con un micrófono activado!");
    navigator.mediaDevices.getUserMedia({ audio: true }).then(stream => {
        mediaRecorder = new MediaRecorder(stream);
        audioChunks = [];
        mediaRecorder.ondataavailable = e => audioChunks.push(e.data);
        mediaRecorder.onstop = evaluarGrabacion;
        mediaRecorder.start();
        
    });
}

function detenerGrabacion() {
    if (mediaRecorder) {
        mediaRecorder.stop();
        alert("La grabación se ha detenido.");
    }
}

function reproducirGrabacion() {
    
    const contenedor = document.getElementById('audio_container');
    contenedor.innerHTML = '<audio controls autoplay src="/audio_grabacion"></audio>';
    
}

function evaluarGrabacion() {
    const audioBlob = new Blob(audioChunks, { type: 'audio/wav' });
    const formData = new FormData();
    formData.append('texto', document.getElementById('texto').value);
    formData.append('audio', audioBlob, 'grabacion.wav');

    fetch('/comparar', {
        method: 'POST',
        body: formData
    })
    .then(resp => resp.json())
    .then(data => {
        const div = document.getElementById('resultado');
        if (data.error) {
            div.innerHTML = '<b>Error:</b> ' + data.error;
        } else {
            let html = '';
            data.resultado.forEach(p => {
                html += `<span class="${p.tipo}">${p.palabra}</span> `;
            });
            html += '<hr>';
            html += `<div class="correcta">✔ Correctas: ${data.resumen.correctas}</div>`;
            html += `<div class="omitida">❌ Omitidas: ${data.resumen.omitidas}</div>`;
            html += `<div class="agregada">➕ Agregadas: ${data.resumen.agregadas}</div>`;
            div.innerHTML = html;
        }
    });
}
