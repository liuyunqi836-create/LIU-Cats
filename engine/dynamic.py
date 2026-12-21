"""GNOME-native slow slideshow; no frame producer or decoder process."""
import hashlib
from xml.etree import ElementTree as ET
from .core import STATE

def slideshow(images):
    root=ET.Element('background')
    for i,image in enumerate(images):
        frame=ET.SubElement(root,'static')
        ET.SubElement(frame,'duration').text='300.0'
        ET.SubElement(frame,'file').text=str(image)
        fade=ET.SubElement(root,'transition',type='overlay')
        ET.SubElement(fade,'duration').text='3.0'
        ET.SubElement(fade,'from').text=str(image)
        ET.SubElement(fade,'to').text=str(images[(i+1)%len(images)])
    content=ET.tostring(root)
    path=STATE/(hashlib.sha256(content).hexdigest()+'.xml')
    if not path.exists():
        with path.open('xb') as f: f.write(content)
    if path.is_symlink() or path.read_bytes()!=content: raise ValueError(path)
    return path
