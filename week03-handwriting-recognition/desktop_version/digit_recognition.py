# Created: 2026-12-09 19:00 (KST)
# Last modified: 2026-12-09 19:20 (KST)
"""
Handwritten Digit Recognition - Desktop version (tkinter).

Draw a digit (0-9) with the mouse in the white box, then press [Recognize].
The model is trained on MNIST the first time and cached afterwards.
"""
import os
import sys
import tkinter as tk

from PIL import Image, ImageDraw

# Use the shared model code in the project root (Study-01).
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import digit_model  # noqa: E402

CANVAS_SIZE = 280
BRUSH = 18


class DigitApp:
    def __init__(self, root, bundle):
        self.root = root
        self.bundle = bundle
        self.last = None

        root.title("Handwritten Digit Recognition")
        root.resizable(False, False)
        root.configure(padx=20, pady=16)

        tk.Label(root, text="Draw a digit (0-9)", font=("Segoe UI", 14, "bold")).pack()
        tk.Label(
            root,
            text=f"Model: {bundle['dataset']} - test accuracy {bundle['accuracy'] * 100:.1f}%",
            fg="#666",
        ).pack(pady=(0, 8))

        self.canvas = tk.Canvas(root, width=CANVAS_SIZE, height=CANVAS_SIZE, bg="white",
                                highlightthickness=2, highlightbackground="#333", cursor="pencil")
        self.canvas.pack()
        # Off-screen PIL image that mirrors the canvas, used for prediction.
        self.image = Image.new("L", (CANVAS_SIZE, CANVAS_SIZE), 255)
        self.draw = ImageDraw.Draw(self.image)

        self.canvas.bind("<Button-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", lambda e: setattr(self, "last", None))

        buttons = tk.Frame(root)
        buttons.pack(pady=10)
        tk.Button(buttons, text="Clear", width=12, command=self.clear).pack(side="left", padx=6)
        tk.Button(buttons, text="Recognize", width=12, bg="#1a73e8", fg="white",
                  command=self.recognize).pack(side="left", padx=6)

        self.result = tk.Label(root, text="Result: -", font=("Segoe UI", 20, "bold"))
        self.result.pack()
        self.detail = tk.Label(root, text="", fg="#555", justify="left", font=("Consolas", 10))
        self.detail.pack(pady=(4, 0))

        root.bind("<Return>", lambda e: self.recognize())
        root.bind("<Escape>", lambda e: self.clear())

    def on_press(self, event):
        self.last = (event.x, event.y)
        self._dot(event.x, event.y)

    def on_drag(self, event):
        if self.last:
            x0, y0 = self.last
            self.canvas.create_line(x0, y0, event.x, event.y, width=BRUSH, fill="black",
                                    capstyle=tk.ROUND, smooth=True)
            self.draw.line([x0, y0, event.x, event.y], fill=0, width=BRUSH)
        self._dot(event.x, event.y)
        self.last = (event.x, event.y)

    def _dot(self, x, y):
        r = BRUSH // 2
        self.canvas.create_oval(x - r, y - r, x + r, y + r, fill="black", outline="black")
        self.draw.ellipse([x - r, y - r, x + r, y + r], fill=0)

    def clear(self):
        self.canvas.delete("all")
        self.draw.rectangle([0, 0, CANVAS_SIZE, CANVAS_SIZE], fill=255)
        self.result.config(text="Result: -")
        self.detail.config(text="")

    def recognize(self):
        output = digit_model.predict(self.bundle, self.image)
        if output is None:
            self.result.config(text="Please draw a digit first")
            self.detail.config(text="")
            return
        digit, confidence, probs = output
        self.result.config(text=f"Result: {digit}  ({confidence * 100:.1f}%)")
        top3 = sorted(range(10), key=lambda d: probs[d], reverse=True)[:3]
        lines = [f"{d}: {'#' * int(probs[d] * 30):<30} {probs[d] * 100:5.1f}%" for d in top3]
        self.detail.config(text="\n".join(lines))


def main():
    print("Preparing the model...")
    bundle = digit_model.load_or_train()
    root = tk.Tk()
    DigitApp(root, bundle)
    root.mainloop()


if __name__ == "__main__":
    main()
