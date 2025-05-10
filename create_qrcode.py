#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
生成支付二维码示例

此脚本用于生成示例支付二维码图片，供软件使用
"""
import os
import sys

try:
    import qrcode
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    print("请先安装所需库: pip install qrcode pillow")
    sys.exit(1)

def create_payment_qrcode(output_path="assets/images/payment_qrcode.png", text="微信支付 - 幸运抽奖软件"):
    """
    创建支付二维码
    
    Args:
        output_path: 输出文件路径
        text: 二维码内容文本
    """
    # 创建目录
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    # 生成QR码
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    
    # 添加数据
    qr.add_data(text)
    qr.make(fit=True)
    
    # 创建图像
    img = qr.make_image(fill_color="black", back_color="white")
    
    # 添加标题
    img = img.convert("RGBA")
    
    # 创建新图像，为了添加标题
    new_img = Image.new("RGBA", (img.width, img.height + 30), "white")
    new_img.paste(img, (0, 30))
    
    # 添加付款标题
    draw = ImageDraw.Draw(new_img)
    try:
        # 尝试加载中文字体
        font = ImageFont.truetype("simhei.ttf", 20)
    except:
        # 如果没有合适的字体，使用默认字体
        font = ImageFont.load_default()
    
    title = "幸运抽奖软件 - 付款码"
    # 计算文本宽度居中显示
    text_width = draw.textlength(title, font=font) if hasattr(draw, 'textlength') else font.getbbox(title)[2] - font.getbbox(title)[0]
    position = ((new_img.width - text_width) // 2, 5)
    
    # 添加文字
    draw.text(position, title, font=font, fill="black")
    
    # 保存图像
    new_img.convert("RGB").save(output_path)
    
    print(f"二维码已生成: {output_path}")

def main():
    """主函数"""
    create_payment_qrcode()
    
if __name__ == "__main__":
    main() 