import os

filt_path = os.path.abspath(__file__)
father_path = os.path.abspath(os.path.dirname(filt_path) + os.path.sep + ".")
offset_w = 10
offset_h = 10
min_pic_size = 160
score_threshold = 0.7
GPU_ID = 0
word_allowed_error = 0.25

# psenet相关
pse_long_size = 960  # 图片长边
pse_model_type = "mobilenetv2"
pse_scale = 1
pse_model_path = os.path.join(father_path, "models/psenet_lite_mbv2.pth")

# crnn相关
nh = 256
crop_alph = 0.2
crnn_type = "lite_lstm"
if crnn_type == "lite_lstm":
    LSTMFLAG = True
    crnn_model_path = os.path.join(father_path, "models/crnn_lite_lstm_dw_v2.pth")
elif crnn_type == "lite_dense":
    LSTMFLAG = False
    crnn_model_path = os.path.join(father_path, "models/crnn_lite_dense_dw.pth")
elif crnn_type == "full_lstm":
    LSTMFLAG = True
    crnn_model_path = os.path.join(father_path, "models/ocr-lstm.pth")
elif crnn_type == "full_dense":
    LSTMFLAG = False
    crnn_model_path = os.path.join(father_path, "models/ocr-dense.pth")

job_list_key_name = 'job_list_table'
result_key_name = 'result_set_table'
image_key_name = 'img_string_table'


REDIS_PASSWORD = os.environ.get("REDIS_PASSWORD", "CHANGE_ME")
REDIS_IP = "172.19.0.3"

flag = True