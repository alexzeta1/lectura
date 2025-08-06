from flask import Flask, render_template, request, jsonify
import os
import tempfile
import soundfile as sf
import numpy as np
import speech_recognition as sr
import difflib
import string
from pydub import AudioSegment
from flask import send_from_directory

app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

@app.route('/audio_grabacion')
def audio_grabacion():
    audio_path = os.path.join(app.config['UPLOAD_FOLDER'], 'grabacion.wav')
    if os.path.exists(audio_path):
        return send_from_directory(app.config['UPLOAD_FOLDER'], 'grabacion.wav')
    else:
        return "No hay grabación disponible", 404
        
def limpiar(texto):
    texto = texto.lower()
    texto = texto.translate(str.maketrans("", "", string.punctuation))
    return texto.split()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/comparar', methods=['POST'])
def comparar():
    texto_original = request.form['texto']
    audio = request.files['audio']
    if audio:
        raw_audio_path = os.path.join(app.config['UPLOAD_FOLDER'], 'grabacion.webm')
        wav_audio_path = os.path.join(app.config['UPLOAD_FOLDER'], 'grabacion.wav')

        # Guardar audio original del navegador
        audio.save(raw_audio_path)

        # Convertir a WAV PCM usando pydub
        try:
            sonido = AudioSegment.from_file(raw_audio_path)
            sonido = sonido.set_frame_rate(16000).set_channels(1).set_sample_width(2)
            sonido.export(wav_audio_path, format="wav")
        except Exception as e:
            return jsonify({'error': f'Error al convertir audio: {str(e)}'})

        recognizer = sr.Recognizer()
        try:
            with sr.AudioFile(wav_audio_path) as source:
                audio_data = recognizer.record(source)
            transcripcion = recognizer.recognize_google(audio_data, language='es-MX')
        except:
            return jsonify({'error': 'No se pudo transcribir el audio'})

        original = limpiar(texto_original)
        leido = limpiar(transcripcion)

        diffs = difflib.ndiff(original, leido)
        resultado = []
        resumen = {'correctas': 0, 'omitidas': 0, 'agregadas': 0}

        for d in diffs:
            if d.startswith("  "):
                resultado.append({'palabra': d[2:], 'tipo': 'correcta'})
                resumen['correctas'] += 1
            elif d.startswith("- "):
                resultado.append({'palabra': d[2:], 'tipo': 'omitida'})
                resumen['omitidas'] += 1
            elif d.startswith("+ "):
                resultado.append({'palabra': d[2:], 'tipo': 'agregada'})
                resumen['agregadas'] += 1

        return jsonify({'resultado': resultado, 'resumen': resumen})

    return jsonify({'error': 'No se recibió audio'})

if __name__ == '__main__':
    app.run(debug=True)
