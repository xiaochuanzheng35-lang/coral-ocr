import base64
from datetime import datetime

import cv2
import numpy as np
from flask import Flask, request, jsonify, render_template, url_for
from flask_cors import CORS
from PIL import Image, ImageDraw, ImageFont
from io import BytesIO
from model import text_predict
import matplotlib.font_manager as fm

app = Flask(__name__)
CORS(app, expose_headers=["*"])


# redis_mq = redisDataBase()
@app.route("/test", methods=["GET"])
def test_ocr():
    return render_template('test.html', url=f"{url_for('ocr')}")


@app.route("/ocr", methods=["POST"])
def ocr():
    file = request.files.get("image_body")
    words_form = request.form.to_dict().get("words")
    is_second_form = request.form.to_dict().get("is_second", False)
    words = request.json.get("words") if request.json is not None else words_form
    is_second = request.json.get("is_second", False) if request.json is not None else is_second_form
    if file == None:
        file = request.json.get("image_path")
    return ocr_identify(file, words, is_second)


def ocr_identify(image_path, words=None, is_second=False):
    try:
        image = Image.open(image_path)
        if image is not None:
            image_array = np.array(image)
        else:
            return jsonify({"status": "fail", "reason": "no image", "status_code": 3001}), 400
        if image_array.shape[-1] == 4:
            image_array = image_array[:, :, :3]
        result, box_list = text_predict(image_array, searching_words=words, is_second=is_second)
        if len(box_list) > 0:
            img_detected_b64 = draw_line(image, box_list)
            result["data"] = {'img_detected': 'data:image/jpeg;base64,' + img_detected_b64}
        return jsonify(result), 200
    except Exception as e:
        try:
            cv2.imwrite(f"{datetime.now().strftime('%m-%d-%H_%M_%S')}error.jpg", image_array)
        except NameError:
            image.save(f"{datetime.now().strftime('%m-%d-%H_%M_%S')}error-raw.png")
        finally:
            return jsonify({"status": "fail", "reason": repr(e), "status_code": 3000}), 400


def draw_line(img, box_list):
    img = img.convert("RGB")
    img_detected = img.copy()
    img_draw = ImageDraw.Draw(img_detected)
    colors = ['red', 'green', 'blue', "purple"]
    for i, rect in enumerate(box_list):
        x1, y1, x2, y2, x3, y3, x4, y4 = rect
        size = int(max(min(x2 - x1, y3 - y2) // 2 + 10, 50))
        myfont = ImageFont.truetype(fm.findfont(fm.FontProperties(family='DejaVu Sans')), size=size)
        fillcolor = colors[i % len(colors)]
        img_draw.text((x1, y1 - size), str(i + 1), font=myfont, fill=fillcolor)
        for xy in [(x1, y1, x2, y2), (x2, y2, x3, y3), (x3, y3, x4, y4), (x4, y4, x1, y1)]:
            img_draw.line(xy=xy, fill=colors[i % len(colors)], width=4)
    output_buffer = BytesIO()
    img_detected.save(output_buffer, format='JPEG')
    byte_data = output_buffer.getvalue()
    return base64.b64encode(byte_data).decode('utf8')


# redis订阅-发布模式  用于相同server内  暂时不使用
# executer = ThreadPoolExecutor()
# executer.submit(redis_mq.listen_task, ocr_identify)
# executer.submit(redis_mq._ping)


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001)
