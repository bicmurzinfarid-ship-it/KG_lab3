from PIL import Image,ImageOps
import numpy as np
import math
import random

file = open('model_1.obj')
img_mat = np.zeros((2000,2000,3),dtype = np.uint8)

v = []
f = []
for s in file:
    sp = s.split()
    if (sp[0]=='v'):
        p = []
        for i in range(1,len(sp)):
            p.append(float(sp[i]))
        v.append(p)
    if (sp[0]=='f'):
        h = []
        for i in range(1,len(sp)):
            sp2 = sp[i].split('/')
            h.append(int(sp2[0]))
        f.append(h)

array_2d = np.full((2000, 2000), 10**18,dtype= np.float64)

def bar_coord(x,y,x0,y0,x1,y1,x2,y2):
    lambda0 = ((x - x2) * (y1 - y2) - (x1 - x2) * (y - y2)) /((x0 - x2) * (y1 - y2) - (x1 - x2) * (y0 - y2))
    lambda1 = ((x0 - x2) * (y - y2) - (x - x2) * (y0 - y2)) /((x0 - x2) * (y1 - y2) - (x1 - x2) * (y0 - y2))
    lambda2 = 1.0 - lambda0 - lambda1
    return lambda0,lambda1,lambda2

def normals(x0,y0,z0,x1,y1,z1,x2,y2,z2):
    a = np.array([[x1-x2, y1-y2],[x1-x0,y1-y0]])  
    Z = np.linalg.det(a)
    b = np.array([[x1-x2, z1-z2],[x1-x0,z1-z0]])  
    Y = -np.linalg.det(b)
    a = np.array([[y1-y2, z1-z2],[y1-y0,z1-z0]])  
    X = np.linalg.det(a)
    return[X,Y,Z]
    
def cos_light(norm):
    light=[0,0,1]
    return np.dot(norm,light)/(np.linalg.norm(light)*np.linalg.norm(norm))

def draw_triangle(image,x0,y0,z0,x1,y1,z1,x2,y2,z2):
    ax = 10000
    ay = 10000

    x0s = ax*x0/z0 + 1000
    y0s = ay*y0/z0 + 1000
    x1s = ax*x1/z1 + 1000
    y1s = ay*y1/z1 + 1000
    x2s = ax*x2/z2 + 1000
    y2s = ay*y2/z2 + 1000

    xmin = max(int(min(x0s, x1s, x2s)), 0)
    xmax = min(int(max(x0s, x1s, x2s)), 1999)
    ymin = max(int(min(y0s, y1s, y2s)), 0)
    ymax = min(int(max(y0s, y1s, y2s)), 1999)


    

    cos = cos_light(normals(x0,y0,z0,x1,y1,z1,x2,y2,z2))



    if cos <0:
        
        for y in range(int(ymin), int(ymax) + 1):
            for x in range(int(xmin), int(xmax) + 1):
                    
                    lambda0, lambda1, lambda2 = bar_coord(x, y, x0s, y0s, x1s, y1s, x2s, y2s)
                    if lambda0 >= 0 and lambda1 >= 0 and lambda2 >= 0:
                        Z = lambda0*z0+lambda1*z1+lambda2*z2
                        if (Z<=array_2d[y,x]):
                            
                            image[y,x] = [-255*cos,25,25]
                            array_2d[y,x] = Z
                        

alfa = math.radians(0)
betta = math.radians(0)
gamma = math.radians(0)
Rx = np.array([[1, 0, 0],
               [0, math.cos(alfa), math.sin(alfa)],
               [0, -math.sin(alfa), math.cos(alfa)]])

Ry = np.array([[math.cos(betta), 0, math.sin(betta)],
               [0, 1, 0],
               [-math.sin(betta), 0, math.cos(betta)]])

Rz = np.array([[math.cos(gamma), math.sin(gamma), 0],
               [-math.sin(gamma), math.cos(gamma), 0],
               [0, 0, 1]])
R = Rz@Ry@Rx

tx = 0
ty = -0.03
tz = 1.0

shift = np.array([tx,ty,tz])



for k in range(len(f)):
    x0 = v[f[k][0]-1][0]
    y0 = v[f[k][0]-1][1]
    z0 = v[f[k][0]-1][2]
    x1 = v[f[k][1]-1][0]
    y1 = v[f[k][1]-1][1]
    z1 = v[f[k][1]-1][2]
    x2 = v[f[k][2]-1][0]
    y2 = v[f[k][2]-1][1]
    z2 = v[f[k][2]-1][2]

    coord0 = np.array([x0,y0,z0])
    coord1 = np.array([x1,y1,z1])
    coord2 = np.array([x2,y2,z2])

    newCoord0 = R @ coord0 + np.array([tx, ty, tz])
    newCoord1 = R @ coord1 + np.array([tx, ty, tz])
    newCoord2 = R @ coord2 + np.array([tx, ty, tz])

    x0, y0, z0 = newCoord0[0], newCoord0[1], newCoord0[2]
    x1, y1, z1 = newCoord1[0], newCoord1[1], newCoord1[2]
    x2, y2, z2 = newCoord2[0], newCoord2[1], newCoord2[2]


    draw_triangle(img_mat,x0,y0,z0,x1,y1,z1,x2,y2,z2)


       
img  = Image.fromarray(img_mat, mode = 'RGB')
img  = ImageOps.flip(img)
img.save('img2.png')