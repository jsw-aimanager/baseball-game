from PIL import Image
import csv,sys,numpy as np
def read(im):
 scale=im.width/850
 pix=np.array(im)
 for re,y0,x1 in [(50,136.5,831),(115,431,831),(174,725,837)]:
  for h in ['ret','adv']:
   for t in range(45,126):
    x=503.5+(x1-503.5)*(t if h=='ret' else 360-t)/360
    lo=round((y0-85)*scale)
    a=pix[lo:round((y0+100)*scale),round((x-.8)*scale):round((x+.8)*scale)].astype(int)
    yy=np.where((a[:,:,2]-a[:,:,0]>80)&(a[:,:,2]-a[:,:,1]>30))[0]
    if len(yy):yield [re,h,t,round(float((y0-(lo+.5+np.median(yy))/scale)/89.5),5)]
if __name__=='__main__':
 writer=csv.writer(sys.stdout,lineterminator='\n')
 writer.writerow(['Re_k','side','angle','Cp'])
 writer.writerows(read(Image.open('fig26.png').convert('RGB')))
