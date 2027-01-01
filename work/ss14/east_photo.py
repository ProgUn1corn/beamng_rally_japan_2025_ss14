import ortho
ortho.x0,ortho.x1,ortho.y0,ortho.y1=285,720,-271,324
orig=ortho.cv.imwrite
def save(name,img):
    return orig('east_'+name,img)
ortho.cv.imwrite=save
ortho.make()

