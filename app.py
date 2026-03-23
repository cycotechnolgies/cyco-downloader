from flask import Flask, request, jsonify
import yt_dlp
import os

app = Flask(__name__)

@app.route('/', methods=['GET'])
def health_check():
    return jsonify({
        "status": "awake", 
        "message": "Extraction server is running and ready!"
    }), 200

@app.route('/extract', methods=['POST'])
def extract_video():
    data = request.get_json()
    
    if not data or 'url' not in data:
        return jsonify({"error": "Missing 'url' in request body"}), 400
        
    url = data['url']
    
    # Configure yt-dlp to extract the best quality direct URL without downloading the file to the server
    ydl_opts = {
        'format': 'best',
        'quiet': True,
        'no_warnings': True,
        'simulate': True, 
        'forceurl': True, 
        'nocheckcertificate': True,
    }
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            # download=False ensures we only grab the metadata and the raw URL
            info = ydl.extract_info(url, download=False)
            direct_url = info.get('url', None)
            
            if direct_url:
                return jsonify({
                    "original_url": url,
                    "direct_url": direct_url,
                    "title": info.get('title', 'Unknown Title')
                }), 200
            else:
                return jsonify({"error": "Could not extract direct URL"}), 500
                
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    # Render assigns a dynamic port, so we must bind to it
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)