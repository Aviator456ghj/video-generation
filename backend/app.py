import sys
import threading
sys.path.append('cogvideo')

from flask import Flask, jsonify, request, send_from_directory
from cogvideo.inference.cli_demo import generate_video
from transformers import pipeline
from scenedetect import detect, AdaptiveDetector, split_video_ffmpeg

app = Flask(__name__, static_folder='../frontend', static_url_path='')

script_generator = None

def initialize_script_generator():
    global script_generator
    script_generator = pipeline('text-generation', model = 'HuggingFaceH4/zephyr-7b-beta')

@app.route('/')
def index():
    return send_from_directory('../frontend', 'index.html')

@app.route('/<path:path>')
def static_proxy(path):
    return send_from_directory('../frontend', path)

@app.route('/api/generate-video', methods=['POST'])
def generate_video_api():
    data = request.get_json()
    prompt = data.get('prompt')

    if not prompt:
        return jsonify({"error": "Prompt is required"}), 400

    try:
        output_path = "./output.mp4"
        generate_video(
            prompt=prompt,
            model_path="THUDM/CogVideoX1.5-5B",
            output_path=output_path,
            generate_type="t2v"
        )
        return jsonify({"message": "Video generated successfully!", "path": output_path})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/generate-script', methods=['POST'])
def generate_script_api():
    if script_generator is None:
        return jsonify({"error": "Script generator is not yet initialized. Please try again in a few moments."}), 503

    data = request.get_json()
    idea = data.get('idea')

    if not idea:
        return jsonify({"error": "Idea is required"}), 400

    try:
        script = script_generator(idea, max_length = 300, num_return_sequences=1)[0]['generated_text']
        return jsonify({"script": script})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/split-video', methods=['POST'])
def split_video_api():
    data = request.get_json()
    video_path = data.get('video_path')

    if not video_path:
        return jsonify({"error": "Video path is required"}), 400

    try:
        scene_list = detect(video_path, AdaptiveDetector())
        split_video_ffmpeg(video_path, scene_list)
        return jsonify({"message": "Video split successfully!", "scenes": scene_list})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    threading.Thread(target=initialize_script_generator).start()
    app.run(debug=True)
