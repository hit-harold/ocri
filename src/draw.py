import AppKit
import Quartz
import objc  # ✅ Required for proper init chaining

from pydantic import BaseModel

from Cocoa import NSApplication, NSWindow, NSView, NSColor


class Rect(BaseModel):
    x: int = 0
    y: int = 0
    w: int = 100
    h: int = 100


class RectCaptureView(NSView):
    def init(self):
        self = objc.super(RectCaptureView, self).init()
        if self is None:
            return None
        self.start = None
        self.end = None
        return self

    def mouseDown_(self, event):
        loc = event.locationInWindow()
        self.start = (loc.x, loc.y)

    def mouseDragged_(self, event):
        loc = event.locationInWindow()
        self.end = (loc.x, loc.y)
        self.setNeedsDisplay_(True)

    def mouseUp_(self, event):
        loc = event.locationInWindow()
        self.end = (loc.x, loc.y)
        AppKit.NSApp().stop_(None)

    def drawRect_(self, _):
        if self.start and self.end:
            ctx = AppKit.NSGraphicsContext.currentContext().graphicsPort()
            AppKit.NSColor.redColor().set()
            Quartz.CGContextSetLineWidth(ctx, 2)

            x0, y0 = self.start
            x1, y1 = self.end

            rect = Quartz.CGRectMake(min(x0, x1), min(y0, y1), abs(x1 - x0), abs(y1 - y0))
            Quartz.CGContextStrokeRect(ctx, rect)


def get_selection() -> Rect:
    app = NSApplication.sharedApplication()

    screen_frame = AppKit.NSScreen.mainScreen().frame()
    window = NSWindow.alloc().initWithContentRect_styleMask_backing_defer_(
        screen_frame,
        AppKit.NSWindowStyleMaskBorderless,
        AppKit.NSBackingStoreBuffered,
        False
    )
    window.setLevel_(AppKit.NSStatusWindowLevel + 1)
    window.setBackgroundColor_(NSColor.clearColor())
    window.setOpaque_(False)
    window.setIgnoresMouseEvents_(False)
    window.setAlphaValue_(0.2)
    window.makeKeyAndOrderFront_(None)

    view = RectCaptureView.alloc().init()
    window.setContentView_(view)

    app.run()
    window.orderOut_(None)

    if view.start and view.end:
        x0, y0 = view.start
        x1, y1 = view.end

        screen_height = AppKit.NSScreen.mainScreen().frame().size.height
        y0, y1 = screen_height - y0, screen_height - y1

        return Rect(x=int(min(x0, x1)), y=int(min(y0, y1)), w=int(abs(x1 - x0)), h=int(abs(y1 - y0)))
    else:
        raise RuntimeError('No region selected — did you complete the drag?')


if __name__ == '__main__':
    rect = get_selection()
    print(repr(rect))
