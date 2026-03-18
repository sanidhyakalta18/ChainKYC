import os
import random
import string
import cv2
import numpy as np
from PIL import Image, ImageDraw

OUTPUT_DIR = "data/pan_dataset/train/PAN Card"
os.makedirs(OUTPUT_DIR, exist_ok=True)

def random_pan():
    letters = ''.join(random.choices(string.ascii_uppercase, k=5))
    numbers = ''.join(random.choices(string.digits, k=4))
    last = random.choice(string.ascii_uppercase)
    return letters + numbers + last

names = [
    "RAHUL SHARMA",
    "PRIYA SINGH",
    "AMAN VERMA",
    "ANJALI GUPTA",
    "ROHIT MEHTA"
]

for i in range(500):

    img = Image.new("RGB", (600, 350), (255,255,255))
    draw = ImageDraw.Draw(img)

    name = random.choice(names)
    pan = random_pan()

    draw.text((50,120),"INCOME TAX DEPARTMENT",(0,0,0))
    draw.text((50,180),f"Name: {name}",(0,0,0))
    draw.text((50,230),f"PAN: {pan}",(0,0,0))

    img = np.array(img)

    # random rotation
    angle = random.uniform(-5,5)
    h,w = img.shape[:2]
    M = cv2.getRotationMatrix2D((w//2,h//2),angle,1)
    img = cv2.warpAffine(img,M,(w,h))

    # random blur
    if random.random() < 0.3:
        img = cv2.GaussianBlur(img,(5,5),0)

    # random noise
    noise = np.random.normal(0,10,img.shape).astype(np.uint8)
    img = cv2.add(img,noise)

    cv2.imwrite(f"{OUTPUT_DIR}/pan_{i}.jpg", img)

print("500 PAN images generated!")