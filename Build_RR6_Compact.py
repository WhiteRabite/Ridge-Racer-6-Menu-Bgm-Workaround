"""Experimental compact menu music patch for RR6 TestBuild-09."""
import argparse, pathlib, struct, subprocess, tempfile, wave, shutil, os
BANK=819546112
CUE=BANK+752
SIZE=11905024
OFFSET=0x5b800
FIELDS='HHHHHBBIIIIBBH'
def require(condition,message):
    if not condition: raise ValueError(message)
def chunks(path):
    blob=path.read_bytes()
    require(blob[:4]==b'RIFF' and blob[8:12]==b'WAVE','Invalid RIFF/WAVE')
    parts={}; pos=12
    while pos+8<=len(blob):
        tag,size=struct.unpack_from('<4sI',blob,pos)
        parts[tag]=blob[pos+8:pos+8+size]
        require(len(parts[tag])==size,'Truncated chunk')
        pos+=8+size+size%2
    return parts

def build(archive,source,encoder,output):
    require(archive.is_file() and source.is_file() and encoder.is_file(),'Missing input file')
    require(archive.resolve()!=output.resolve() and not output.exists(),'Output must be a new file')
    with archive.open('rb') as f:
        f.seek(CUE+16)
        require(f.read(8)==struct.pack('>II',SIZE,OFFSET),'Unsupported archive layout')
    start=BANK+6144+OFFSET
    require(archive.stat().st_size>=start+SIZE,'Truncated archive')
    with wave.open(str(source),'rb') as wav:
        duration=wav.getnframes()/wav.getframerate()
        require(wav.getnchannels()==2 and wav.getframerate()==44100,'Use stereo 44.1 kHz PCM WAV')
    require(abs(duration-447.5)<2,'Expected full Find Your Way track (~447.5 seconds)')
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        tmp=pathlib.Path(tmp)
        for quality in (60,40,20,5,1):
            target=tmp/f'q{quality}.xma'
            subprocess.run([str(encoder.resolve()),str(source.resolve()),'/q',str(quality),'/t',str(target.resolve())],check=True)
            parts=chunks(target); data=parts[b'data']; count,=struct.unpack_from('<I',parts[b'seek'],4)
            if not 0<count<=4095: continue
            fmt=struct.unpack('<'+FIELDS,parts[b'fmt '])
            require(fmt[0]==0x165 and fmt[8]==44100 and len(data)==count*2048,'Unexpected XMA format')
            last,=struct.unpack_from('<I',parts[b'seek'],len(parts[b'seek'])-4)
            require(abs(last/fmt[8]-duration)<1,'Encoded duration mismatch')
            staged=tmp/'RRM.DAT'; shutil.copyfile(archive,staged)
            with staged.open('r+b') as f:
                f.seek(CUE+16); f.write(struct.pack('>I',len(data)))
                f.seek(CUE+172); f.write(struct.pack('>'+FIELDS,*fmt))
                f.seek(start); f.write(data); f.seek(start)
                require(f.read(len(data))==data,'Readback failed')
            require(not output.exists(),'Output already exists')
            os.rename(staged,output)
            print(f'Built {output}: {count} packets, quality {quality}'); return
        raise ValueError('No full-length encode fits packet budget')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('archive','wav','encoder','output'): p.add_argument('--'+name,required=True,type=pathlib.Path)
    a=p.parse_args(); build(a.archive,a.wav,a.encoder,a.output)
