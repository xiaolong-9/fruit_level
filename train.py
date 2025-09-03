# coding:utf-8
from ultralytics import YOLO

model = YOLO(r"D:\PycharmProjects\fruit_level\fruit_level\fruit_level_detection\ultralytics\cfg\models\v8\yolov8-CA.yaml")
# Use the model
if __name__ == '__main__':
    # Use the model
    yaml_path = r'data\data.yaml'
    results = model.train(data=yaml_path, epochs=15, batch=15,workers=8)




