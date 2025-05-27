import io

# pyobjc
import Quartz
import Vision
import AppKit

from PIL import Image


def capture_screen_region(x, y, w, h):
    rect = Quartz.CGRectMake(x, y, w, h)
    image = Quartz.CGDisplayCreateImageForRect(Quartz.CGMainDisplayID(), rect)
    rep = AppKit.NSBitmapImageRep.alloc().initWithCGImage_(image)
    data = rep.representationUsingType_properties_(AppKit.NSPNGFileType, None)
    return Image.open(io.BytesIO(data.bytes()))


def perform_ocr(pil_image):
    buf = io.BytesIO()
    pil_image.save(buf, format='PNG')
    nsdata = AppKit.NSData.alloc().initWithBytes_length_(buf.getvalue(), len(buf.getvalue()))

    req_handler = Vision.VNImageRequestHandler.alloc().initWithData_options_(nsdata, None)
    request = Vision.VNRecognizeTextRequest.alloc().init()
    request.setRecognitionLevel_(Vision.VNRequestTextRecognitionLevelAccurate)

    success, error = req_handler.performRequests_error_([request], None)
    if not success:
        raise RuntimeError(f'OCR failed: {error}')
    results = request.results() or []

    # return '\n'.join([r.topCandidates_(1)[0].string() for r in results if r.topCandidates_(1)])

    # Extract bounding boxes and text
    observations = []
    for r in results:
        if r.topCandidates_(1):
            text = r.topCandidates_(1)[0].string()
            box = r.boundingBox()
            observations.append((box.origin.y, box.origin.x, text))

    # Sort top-to-bottom, then left-to-right
    observations.sort(key=lambda b: (-b[0], b[1]))

    # Group by line using y-coordinate proximity
    lines = []
    current_line = []
    prev_y = None
    for y, x, text in observations:
        if prev_y is None or abs(y - prev_y) < 0.01:
            current_line.append((x, text))
        else:
            current_line.sort()
            lines.append(' '.join(t for _, t in current_line))
            current_line = [(x, text)]
        prev_y = y
    if current_line:
        current_line.sort()
        lines.append(' '.join(t for _, t in current_line))

    return '\n'.join(lines)


if __name__ == '__main__':
    image = capture_screen_region(x=0, y=0, w=600, h=50)
    text = perform_ocr(image)
    print(text)
