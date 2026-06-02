# 部署

## 环境配置

* Python 3.8+
* PyTorch 1.10+
* repo内提供了一个文本文件```install_helper.txt```，运行```pip install -r install_helper.txt```可一键安装所有需要的文件
* demo用模型的目录位置为./demo/demo_model.pth

## App版本运行

```
python App_Inference.py
```
按照图形界面指示导入model.pth和需要推理的图片文件即可完成推理
演示视频：./demo/demo_app_version.mp4

## Web版本运行
* 需要额外环境配置：gradio（运行```pip install gradio```安装）
```
python Inference.py
```
在Web界面按照指示导入model.pth和需要推理的图片文件即可完成推理
演示视频：./demo/demo_web_version.webm