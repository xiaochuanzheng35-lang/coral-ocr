import numpy as np
from PIL import Image
import itertools
from config import *
from crnn import FullCrnn, LiteCrnn, CRNNHandle
from crnn.keys import alphabetChinese as alphabet
from psenet import PSENet, PSENetHandel
from utils import crop_rect, sorted_boxes

text_detect_net = PSENet(backbone=pse_model_type, pretrained=False, result_num=6, scale=pse_scale)

text_handle = PSENetHandel(pse_model_path, text_detect_net, pse_scale, gpu_id=GPU_ID)
crnn_net = None

if crnn_type == "full_lstm" or crnn_type == "full_dense":
    crnn_net = FullCrnn(32, 1, len(alphabet) + 1, nh, n_rnn=2, leakyRelu=False, lstmFlag=LSTMFLAG)
elif crnn_type == "lite_lstm" or crnn_type == "lite_dense":
    crnn_net = LiteCrnn(32, 1, len(alphabet) + 1, nh, n_rnn=2, leakyRelu=False, lstmFlag=LSTMFLAG)

assert crnn_type is not None
crnn_handle = CRNNHandle(crnn_model_path, crnn_net, gpu_id=GPU_ID)


def crnnRec(im, rects_re, searching_words=None, is_second=False):
    """
    crnn模型，ocr识别
    @@model,
    @@converter,
    @@im:Array
    @@text_recs:text box
    @@ifIm:是否输出box对应的img

    """
    results = []
    im = Image.fromarray(im)
    if searching_words is not None:
        for index, rect in enumerate(rects_re):

            degree, w, h, cx, cy = rect
            partImg = crop_rect(im, ((cx, cy), (h, w), degree))
            partImg = Image.fromarray(partImg).convert('L')
            if partImg.size[0] /(partImg.size[1]/32) <= 4:  # 对于细长的bbox，resize到正方形后，某一维会过小导致没法做max pooling
                continue
            simPred = crnn_handle.predict(partImg).strip().strip('",.\n').strip("'/\\")  ##识别的文本
            length = len(searching_words)
            mark = 0
            for words in itertools.zip_longest(searching_words, simPred):
                if words[0] != words[1]:
                    mark += 1
                if mark >= word_allowed_error * length:
                    break
            else:
                if is_second is False:
                    return {"status": "success",
                            "result": {'cx': round(cx, 2), 'cy': round(cy, 2), 'text': simPred}}, []
                else:
                    is_second = False
                    continue
        else:
            return {"status": "not found"}, []
    else:
        box_list = []
        for index, rect in enumerate(rects_re):
            degree, w, h, cx, cy = rect
            partImg = crop_rect(im, ((cx, cy), (h, w), degree))
            partImg = Image.fromarray(partImg).convert('L')
            if partImg.size[0] /(partImg.size[1]/32) <= 4:  # 对于细长的bbox，resize到正方形后，某一维会过小导致没法做max pooling
                continue
            simPred = crnn_handle.predict(partImg)  ##识别的文本
            if simPred.strip() != u'':
                if degree > -45:
                    w, h = h, w
                x1 = cx - 1 / 2 * w
                y1 = cy - 1 / 2 * h
                x2 = cx + 1 / 2 * w
                y2 = cy - 1 / 2 * h
                x3 = cx + 1 / 2 * w
                y3 = cy + 1 / 2 * h
                x4 = cx - 1 / 2 * w
                y4 = cy + 1 / 2 * h
                box_list.append([x1, y1, x2, y2, x3, y3, x4, y4])
                results.append({'cx': round(cx, 2), 'cy': round(cy, 2), 'text': simPred, 'width': w, 'height': h } )
        return {"status": "success", "result": results}, box_list


def text_predict(img, searching_words, is_second):
    rects_re = text_handle.predict(img, searching_words, long_size=pse_long_size)
    return crnnRec(np.array(img), rects_re, searching_words, is_second)


if __name__ == "__main__":
    pass
