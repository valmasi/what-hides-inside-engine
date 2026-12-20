import numpy as np
from kokoro_onnx import Kokoro
class TypedSession:
    """Respect the declared speed type across Kokoro ONNX exports."""
    def __init__(self,session):
        self.inner=session
    def __getattr__(self,attr):
        return getattr(self.inner,attr)
    def run(self,outputs,inputs,*args,**kwargs):
        dtypes={'tensor(float)':np.float32,'tensor(int64)':np.int64,'tensor(int32)':np.int32}
        for meta in self.inner.get_inputs():
            if meta.name in inputs and meta.type in dtypes:
                inputs[meta.name]=np.asarray(inputs[meta.name],dtype=dtypes[meta.type])
        return self.inner.run(outputs,inputs,*args,**kwargs)
def load():
    tts=Kokoro('kokoro-v1.0.onnx','voices-v1.0.bin')
    tts.sess=TypedSession(tts.sess)
    return tts
