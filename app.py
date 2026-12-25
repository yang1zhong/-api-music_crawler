from flask import Flask, render_template, request, jsonify
import subprocess
import threading

app = Flask(__name__)

logs = []
downloading = False
SAVE_DIR = r"D:\projeck-music\存储文件"

def run_download(song, singer):
    global logs, downloading
    logs = []
    downloading = True
    logs.append(f"[开始] 下载：{singer} - {song}")

    try:
        process = subprocess.Popen(
            [
                "python", "download_joker_xue_final.py",
                song, singer
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            encoding="utf-8",
            text=True
        )

        for line in iter(process.stdout.readline, ''):
            if line.strip():
                logs.append(line.strip())

        process.wait()
        logs.append("[完成] 下载任务结束！")
    except Exception as e:
        logs.append(f"[错误] {str(e)}")
    finally:
        downloading = False

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/start', methods=['POST'])
def start():
    global downloading
    if downloading:
        return jsonify({"ok": False, "msg": "正在下载中..."})
    
    data = request.get_json()
    song = data.get('song', '').strip()
    singer = data.get('singer', '').strip()
    
    if not song or not singer:
        return jsonify({"ok": False, "msg": "请输入歌曲名和歌手名！"})
    
    threading.Thread(target=run_download, args=(song, singer)).start()
    return jsonify({"ok": True, "msg": "开始下载！"})

@app.route('/status')
def status():
    return jsonify({
        "logs": logs,
        "downloading": downloading,
        "save_dir": SAVE_DIR
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)