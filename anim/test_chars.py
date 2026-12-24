import os
from chars import *
cv=Canvas(); cv.clear(rgb('#F4E6CC'))
def f(c):
    char(c,'kid',260,800,s=1.6,t=0.4)
    char(c,'kid',560,800,s=1.6,t=0.4,walk=1.0,mouth='laugh',eyes='happy',wind=0.8)
    char(c,'adult',900,850,s=1.5,t=0.8,mouth='sing',hands=[(-40,-170),(48,-150)])
    char(c,'gma',1250,850,s=1.5,t=0.3,eyes='happy',fan=-20,hands=[(-45,-80),(40,-150)])
    char(c,'young',1600,850,s=1.5,t=0.5,wind=0.9,look=0.6,tear=0.4)
    char(c,'gma',300,1060,s=1.0,t=0.3,back=True); char(c,'kid',420,1060,s=1.0,t=0.3,back=True); char(c,'young',540,1060,s=1.0,back=True)
    char(c,'gma',800,1040,s=1.0,t=0.3,sit=True,eyes='closed',mouth='sing')
cv.layer(f)
import cv2; a=cv.array(); os.makedirs('out',exist_ok=True); cv2.imwrite('out/chars.png',a[:,:,:3])
