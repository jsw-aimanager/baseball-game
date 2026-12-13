import ctypes as c,numpy as np,sys,hashlib
data=sys.stdin.buffer.read()
assert hashlib.sha256(data).hexdigest()=='a59dacbc5f8cfd92eb6c51982020bd1054770d322b8789d904db4a3c867c701b'
h=c.CDLL('libhdf5_serial_hl.so.310')
h.H5LTopen_file_image.restype=c.c_longlong
f=c.c_longlong(h.H5LTopen_file_image(c.c_char_p(data),c.c_size_t(len(data)),0))
assert f.value>0
def get(name):
 key=name.encode()
 d=c.c_int()
 assert h.H5LTget_dataset_ndims(f,key,c.byref(d))>=0
 dims=(c.c_ulonglong*d.value)()
 assert h.H5LTget_dataset_info(f,key,dims,None,None)>=0
 a=np.empty(tuple(dims))
 assert h.H5LTread_dataset_double(f,key,c.c_void_p(a.ctypes.data))>=0
 print(name,a.shape,np.nanmin(a),np.nanmax(a),np.isfinite(a).sum())
 return a
X,Y,U,V,W,P=map(get,'XYUVWP')
h.H5Fclose(f)
r=np.hypot(X,Y)
wall=np.abs(r-1)<1e-6
outer=(np.abs(X)>5.99999)|(Y>5.99999)
print('wall and outer',wall.sum(),outer.sum())
print('wall max absolute error, V-Y U W',*(np.abs(x[wall]).max() for x in (V-Y,U,W)))
print('outer maxima',*(np.abs(x[outer]).max() for x in (U,V,W)))
print('first off-surface distance',np.min(r[r>1.000001])-1)
print('wall P extrema',P[wall].min(),P[wall].max())
print('U V W at max wall Y',*[x[wall][Y[wall].argmax()] for x in (U,V,W)])
