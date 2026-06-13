"""
Age Detection System — Graphical User Interface
=================================================
A polished Tkinter-based GUI that allows users to:
  • Upload an image and detect faces + predict ages
  • Start / stop a live webcam feed with real-time age detection
"""

import os
import platform
import sys
import threading
import queue
import tkinter as tk
from tkinter import filedialog, messagebox
from datetime import datetime

import cv2
import numpy as np
from PIL import Image, ImageTk

from age_detector import AgeDetector

# ---------------------------------------------------------------------------
#  Theme / style constants
# ---------------------------------------------------------------------------
BG_DARK = "#0f1117"
BG_CARD = "#1a1d27"
BG_CARD_HOVER = "#22263a"
ACCENT = "#00dc82"
ACCENT_DIM = "#00b86b"
ACCENT_GLOW = "#00dc8233"
TEXT_PRIMARY = "#e8eaf0"
TEXT_SECONDARY = "#8b8fa3"
BORDER = "#2a2e3f"
DANGER = "#ff4757"
DANGER_DIM = "#e0404f"
FONT_FAMILY = "Segoe UI"
FONT_TITLE = (FONT_FAMILY, 22, "bold")
FONT_SUBTITLE = (FONT_FAMILY, 11)
FONT_BUTTON = (FONT_FAMILY, 11, "bold")
FONT_LABEL = (FONT_FAMILY, 10)
FONT_SMALL = (FONT_FAMILY, 9)
FONT_STAT_VALUE = (FONT_FAMILY, 26, "bold")
FONT_STAT_LABEL = (FONT_FAMILY, 9)

CANVAS_W, CANVAS_H = 720, 480


# ---------------------------------------------------------------------------
#  Rounded-rectangle helper (Tkinter only draws rectangles by default)
# ---------------------------------------------------------------------------
def _rounded_rect(canvas, x1, y1, x2, y2, r=12, **kw):
    """Draw a rounded rectangle on a Tkinter canvas."""
    points = [
        x1 + r, y1,
        x2 - r, y1,
        x2, y1,
        x2, y1 + r,
        x2, y2 - r,
        x2, y2,
        x2 - r, y2,
        x1 + r, y2,
        x1, y2,
        x1, y2 - r,
        x1, y1 + r,
        x1, y1,
    ]
    return canvas.create_polygon(points, smooth=True, **kw)


# ---------------------------------------------------------------------------
#  Application
# ---------------------------------------------------------------------------
class AgeDetectionApp:
    """Main application window."""

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("AgeVision")
        self.root.configure(bg=BG_DARK)
        self.root.minsize(960, 680)
        self.root.resizable(True, True)

        # State
        self.detector: AgeDetector | None = None
        self.cap: cv2.VideoCapture | None = None
        self.webcam_running = False
        self._after_id = None
        self._current_image_tk = None  # prevent GC
        self._detection_results: list[dict] = []
        self._frame_queue = queue.Queue(maxsize=2)  # thread-safe frame passing
        self._webcam_thread: threading.Thread | None = None

        # Build the UI
        self._build_header()
        self._build_body()
        self._build_footer()

        # Try loading models eagerly
        self._load_models()

    # ------------------------------------------------------------------
    #  Model loading
    # ------------------------------------------------------------------
    def _load_models(self):
        """Instantiate AgeDetector (loads networks into memory)."""
        try:
            self.detector = AgeDetector()
            self._set_status("Models loaded — ready to detect!", ACCENT)
        except FileNotFoundError as exc:
            self._set_status(str(exc), DANGER)
            messagebox.showerror(
                "Models Missing",
                "Pre-trained model files not found.\n\n"
                "Please run:\n  python download_models.py\n\n"
                "Then restart the application.",
            )

    # ------------------------------------------------------------------
    #  UI construction
    # ------------------------------------------------------------------
    def _build_header(self):
        header = tk.Frame(self.root, bg=BG_DARK, pady=14, padx=20)
        header.pack(fill=tk.X)

        # Title area
        title_frame = tk.Frame(header, bg=BG_DARK)
        title_frame.pack(side=tk.LEFT)

        # Emoji icon
        icon_label = tk.Label(
            title_frame,
            text="👁️",
            font=(FONT_FAMILY, 24),
            bg=BG_DARK,
            fg=TEXT_PRIMARY,
        )
        icon_label.pack(side=tk.LEFT, padx=(0, 10))

        text_frame = tk.Frame(title_frame, bg=BG_DARK)
        text_frame.pack(side=tk.LEFT)

        tk.Label(
            text_frame,
            text="AgeVision",
            font=(FONT_FAMILY, 24, "bold"),
            bg=BG_DARK,
            fg=ACCENT,
        ).pack(anchor="w")
        tk.Label(
            text_frame,
            text="Real-time face detection & age prediction powered by OpenCV + Deep Learning",
            font=FONT_SUBTITLE,
            bg=BG_DARK,
            fg=TEXT_SECONDARY,
        ).pack(anchor="w")

        # Separator line
        sep = tk.Frame(self.root, bg=BORDER, height=1)
        sep.pack(fill=tk.X)

    def _build_body(self):
        body = tk.Frame(self.root, bg=BG_DARK, padx=20, pady=10)
        body.pack(fill=tk.BOTH, expand=True)

        # --- Left: canvas area ---
        left = tk.Frame(body, bg=BG_DARK)
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Canvas card
        canvas_card = tk.Frame(left, bg=BG_CARD, bd=0, highlightbackground=BORDER, highlightthickness=1)
        canvas_card.pack(fill=tk.BOTH, expand=True)

        self.canvas = tk.Canvas(
            canvas_card,
            bg="#13151d",
            highlightthickness=0,
            width=CANVAS_W,
            height=CANVAS_H,
        )
        self.canvas.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)

        # Placeholder text
        self._draw_placeholder()

        # --- Right: controls & info ---
        right = tk.Frame(body, bg=BG_DARK, width=250)
        right.pack(side=tk.RIGHT, fill=tk.Y, padx=(16, 0))
        right.pack_propagate(False)

        # Controls card
        ctrl_card = tk.Frame(right, bg=BG_CARD, bd=0, highlightbackground=BORDER, highlightthickness=1)
        ctrl_card.pack(fill=tk.X, pady=(0, 12))

        tk.Label(
            ctrl_card,
            text="⚡  Controls",
            font=(FONT_FAMILY, 12, "bold"),
            bg=BG_CARD,
            fg=TEXT_PRIMARY,
            anchor="w",
        ).pack(fill=tk.X, padx=14, pady=(14, 8))

        tk.Label(
            ctrl_card,
            text="Upload an image or start webcam\nto begin age detection.",
            font=FONT_SMALL,
            bg=BG_CARD,
            fg=TEXT_SECONDARY,
            anchor="w",
            justify=tk.LEFT,
        ).pack(fill=tk.X, padx=14, pady=(0, 12))

        self.btn_upload = self._make_button(
            ctrl_card, "📁  Upload Image", self._on_upload, ACCENT, ACCENT_DIM
        )
        self.btn_upload.pack(fill=tk.X, padx=14, pady=(0, 6))

        self.btn_webcam = self._make_button(
            ctrl_card, "📷  Start Webcam", self._on_webcam_toggle, "#3b82f6", "#2563eb"
        )
        self.btn_webcam.pack(fill=tk.X, padx=14, pady=(0, 6))

        self.btn_save = self._make_button(
            ctrl_card, "💾  Save Result", self._on_save, "#8b5cf6", "#7c3aed"
        )
        self.btn_save.pack(fill=tk.X, padx=14, pady=(0, 14))

        # Stats card
        stats_card = tk.Frame(right, bg=BG_CARD, bd=0, highlightbackground=BORDER, highlightthickness=1)
        stats_card.pack(fill=tk.X, pady=(0, 12))

        tk.Label(
            stats_card,
            text="📊  Detection Results",
            font=(FONT_FAMILY, 12, "bold"),
            bg=BG_CARD,
            fg=TEXT_PRIMARY,
            anchor="w",
        ).pack(fill=tk.X, padx=14, pady=(14, 10))

        # Faces detected
        stat_row1 = tk.Frame(stats_card, bg=BG_CARD)
        stat_row1.pack(fill=tk.X, padx=14, pady=(0, 4))
        tk.Label(stat_row1, text="Faces Detected", font=FONT_STAT_LABEL, bg=BG_CARD, fg=TEXT_SECONDARY).pack(
            side=tk.LEFT
        )
        self.lbl_face_count = tk.Label(
            stat_row1, text="0", font=(FONT_FAMILY, 14, "bold"), bg=BG_CARD, fg=ACCENT
        )
        self.lbl_face_count.pack(side=tk.RIGHT)

        sep2 = tk.Frame(stats_card, bg=BORDER, height=1)
        sep2.pack(fill=tk.X, padx=14, pady=4)

        # Detection list (scrollable)
        self.detection_list_frame = tk.Frame(stats_card, bg=BG_CARD)
        self.detection_list_frame.pack(fill=tk.BOTH, expand=True, padx=14, pady=(4, 14))

        self.lbl_no_detections = tk.Label(
            self.detection_list_frame,
            text="No faces detected yet.",
            font=FONT_SMALL,
            bg=BG_CARD,
            fg=TEXT_SECONDARY,
        )
        self.lbl_no_detections.pack(anchor="w")

        # Display placeholder text below if needed, or leave blank to give detection results more room
        tk.Label(
            right,
            text="✨ AgeVision uses deep learning\nto predict age groups locally.",
            font=(FONT_FAMILY, 9, "italic"),
            bg=BG_DARK,
            fg=TEXT_SECONDARY,
            anchor="w",
            justify=tk.LEFT
        ).pack(side=tk.BOTTOM, pady=(0, 10))

    def _build_footer(self):
        sep = tk.Frame(self.root, bg=BORDER, height=1)
        sep.pack(fill=tk.X)

        footer = tk.Frame(self.root, bg=BG_DARK, pady=8, padx=20)
        footer.pack(fill=tk.X)

        self.status_label = tk.Label(
            footer,
            text="Initializing…",
            font=FONT_SMALL,
            bg=BG_DARK,
            fg=TEXT_SECONDARY,
            anchor="w",
        )
        self.status_label.pack(side=tk.LEFT)

        tk.Label(
            footer,
            text="OpenCV + Deep Learning",
            font=FONT_SMALL,
            bg=BG_DARK,
            fg=TEXT_SECONDARY,
        ).pack(side=tk.RIGHT)

    # ------------------------------------------------------------------
    #  Widget helpers
    # ------------------------------------------------------------------
    def _make_button(self, parent, text, command, bg_color, active_color):
        btn = tk.Button(
            parent,
            text=text,
            font=FONT_BUTTON,
            bg=bg_color,
            fg="#ffffff",
            activebackground=active_color,
            activeforeground="#ffffff",
            bd=0,
            relief=tk.FLAT,
            cursor="hand2",
            padx=10,
            pady=8,
            command=command,
        )
        # Hover effects
        btn.bind("<Enter>", lambda e, b=btn, c=active_color: b.config(bg=c))
        btn.bind("<Leave>", lambda e, b=btn, c=bg_color: b.config(bg=c))
        return btn

    def _draw_placeholder(self):
        self.canvas.delete("all")
        self.canvas.update_idletasks()
        w = self.canvas.winfo_width() or CANVAS_W
        h = self.canvas.winfo_height() or CANVAS_H
        self.canvas.create_text(
            w // 2,
            h // 2 - 20,
            text="📷",
            font=(FONT_FAMILY, 40),
            fill=TEXT_SECONDARY,
        )
        self.canvas.create_text(
            w // 2,
            h // 2 + 30,
            text="Upload an image or start the webcam",
            font=(FONT_FAMILY, 12),
            fill=TEXT_SECONDARY,
        )

    def _set_status(self, text, color=TEXT_SECONDARY):
        self.status_label.config(text=text, fg=color)

    def _update_stats(self, detections):
        """Refresh the detection results panel."""
        self._detection_results = detections
        self.lbl_face_count.config(text=str(len(detections)))

        # Clear previous widgets
        for w in self.detection_list_frame.winfo_children():
            w.destroy()

        if not detections:
            self.lbl_no_detections = tk.Label(
                self.detection_list_frame,
                text="No faces detected.",
                font=FONT_SMALL,
                bg=BG_CARD,
                fg=TEXT_SECONDARY,
            )
            self.lbl_no_detections.pack(anchor="w")
            return

        colors = [
            "#f472b6", "#fb923c", "#facc15", "#4ade80",
            "#22d3ee", "#818cf8", "#a78bfa", "#e879f9",
        ]
        for i, det in enumerate(detections):
            col = colors[i % len(colors)]
            row = tk.Frame(self.detection_list_frame, bg=BG_CARD)
            row.pack(fill=tk.X, pady=2)
            tk.Label(
                row,
                text=f"Face {i + 1}",
                font=FONT_SMALL,
                bg=BG_CARD,
                fg=TEXT_SECONDARY,
            ).pack(side=tk.LEFT)
            tk.Label(
                row,
                text=det["age"],
                font=(FONT_FAMILY, 10, "bold"),
                bg=BG_CARD,
                fg=col,
            ).pack(side=tk.RIGHT)

    # ------------------------------------------------------------------
    #  Display helpers
    # ------------------------------------------------------------------
    def _display_cv_image(self, cv_img):
        """Show a BGR OpenCV image on the canvas, scaled to fit."""
        rgb = cv2.cvtColor(cv_img, cv2.COLOR_BGR2RGB)
        pil_img = Image.fromarray(rgb)

        cw = self.canvas.winfo_width()
        ch = self.canvas.winfo_height()
        if cw <= 1 or ch <= 1:
            cw, ch = CANVAS_W, CANVAS_H

        # Scale to fit while keeping aspect ratio
        scale = min(cw / pil_img.width, ch / pil_img.height)
        new_w = max(1, int(pil_img.width * scale))
        new_h = max(1, int(pil_img.height * scale))
        pil_img = pil_img.resize((new_w, new_h), Image.LANCZOS)

        self._current_image_tk = ImageTk.PhotoImage(pil_img)
        self.canvas.delete("all")
        self.canvas.create_image(cw // 2, ch // 2, anchor=tk.CENTER, image=self._current_image_tk)

    # ------------------------------------------------------------------
    #  Actions
    # ------------------------------------------------------------------
    def _on_upload(self):
        if self.detector is None:
            messagebox.showwarning("Models Not Loaded", "Please download models first.")
            return

        # Stop webcam if running
        if self.webcam_running:
            self._stop_webcam()

        filetypes = [
            ("Image files", "*.jpg *.jpeg *.png *.bmp *.webp"),
            ("All files", "*.*"),
        ]
        path = filedialog.askopenfilename(title="Select an Image", filetypes=filetypes)
        if not path:
            return

        self._set_status(f"Processing {os.path.basename(path)} …", "#3b82f6")
        self.root.update_idletasks()

        try:
            result_frame, detections = self.detector.process_image(path)
            self._display_cv_image(result_frame)
            self._update_stats(detections)
            self._last_result_frame = result_frame

            n = len(detections)
            self._set_status(
                f"✓ Detected {n} face{'s' if n != 1 else ''} in {os.path.basename(path)}",
                ACCENT,
            )
        except Exception as exc:
            self._set_status(f"Error: {exc}", DANGER)
            messagebox.showerror("Processing Error", str(exc))

    def _on_webcam_toggle(self):
        if self.webcam_running:
            self._stop_webcam()
        else:
            self._start_webcam()

    def _start_webcam(self):
        if self.detector is None:
            messagebox.showwarning("Models Not Loaded", "Please download models first.")
            return

        # Use DirectShow backend on Windows for reliable webcam access
        if platform.system() == "Windows":
            self.cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        else:
            self.cap = cv2.VideoCapture(0)

        if not self.cap.isOpened():
            self._set_status("Could not open webcam!", DANGER)
            messagebox.showerror("Webcam Error", "Failed to open the default camera.")
            return

        # Set reasonable resolution
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

        self.webcam_running = True
        self.btn_webcam.config(text="Stop Webcam", bg=DANGER)
        self.btn_webcam.bind("<Enter>", lambda e: self.btn_webcam.config(bg=DANGER_DIM))
        self.btn_webcam.bind("<Leave>", lambda e: self.btn_webcam.config(bg=DANGER))
        self._set_status("Webcam active - detecting faces in real time...", "#3b82f6")

        # Clear the queue
        while not self._frame_queue.empty():
            try:
                self._frame_queue.get_nowait()
            except queue.Empty:
                break

        # Start background thread for capture + detection
        self._webcam_thread = threading.Thread(target=self._webcam_capture_thread, daemon=True)
        self._webcam_thread.start()

        # Start polling for results on the main thread
        self._poll_webcam_frames()

    def _webcam_capture_thread(self):
        """Background thread: captures frames, runs DNN, puts results in queue."""
        while self.webcam_running:
            if self.cap is None or not self.cap.isOpened():
                break
            ret, frame = self.cap.read()
            if not ret:
                break

            # Run face detection + age prediction (slow, but off main thread)
            result_frame, detections = self.detector.process_frame(frame)

            # Put into queue, drop old frames if queue is full
            try:
                self._frame_queue.put_nowait((result_frame, detections))
            except queue.Full:
                # Drop the oldest frame and put the new one
                try:
                    self._frame_queue.get_nowait()
                except queue.Empty:
                    pass
                try:
                    self._frame_queue.put_nowait((result_frame, detections))
                except queue.Full:
                    pass

    def _poll_webcam_frames(self):
        """Main-thread poller: reads processed frames from the queue and updates the GUI."""
        if not self.webcam_running:
            return

        try:
            result_frame, detections = self._frame_queue.get_nowait()
            self._display_cv_image(result_frame)
            self._update_stats(detections)
            self._last_result_frame = result_frame
        except queue.Empty:
            pass  # No new frame yet, just keep polling

        # Poll again in ~30ms
        self._after_id = self.root.after(30, self._poll_webcam_frames)

    def _stop_webcam(self):
        self.webcam_running = False
        # Wait for capture thread to finish
        if self._webcam_thread and self._webcam_thread.is_alive():
            self._webcam_thread.join(timeout=2.0)
        self._webcam_thread = None
        if self._after_id:
            self.root.after_cancel(self._after_id)
            self._after_id = None
        if self.cap:
            self.cap.release()
            self.cap = None
        self.btn_webcam.config(text="Start Webcam", bg="#3b82f6")
        self.btn_webcam.bind("<Enter>", lambda e: self.btn_webcam.config(bg="#2563eb"))
        self.btn_webcam.bind("<Leave>", lambda e: self.btn_webcam.config(bg="#3b82f6"))
        self._set_status("Webcam stopped.", TEXT_SECONDARY)

    def _on_save(self):
        """Save the last result frame to disk."""
        if not hasattr(self, "_last_result_frame") or self._last_result_frame is None:
            messagebox.showinfo("Nothing to Save", "Run a detection first.")
            return

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        default_name = f"age_detection_{timestamp}.jpg"
        path = filedialog.asksaveasfilename(
            title="Save Result",
            defaultextension=".jpg",
            initialfile=default_name,
            filetypes=[("JPEG", "*.jpg"), ("PNG", "*.png"), ("All files", "*.*")],
        )
        if not path:
            return
        cv2.imwrite(path, self._last_result_frame)
        self._set_status(f"✓ Saved to {os.path.basename(path)}", ACCENT)


# ---------------------------------------------------------------------------
#  Entry point
# ---------------------------------------------------------------------------
def main():
    root = tk.Tk()

    # Centre the window on screen
    sw = root.winfo_screenwidth()
    sh = root.winfo_screenheight()
    ww, wh = 1080, 720
    x = (sw - ww) // 2
    y = (sh - wh) // 2
    root.geometry(f"{ww}x{wh}+{x}+{y}")

    app = AgeDetectionApp(root)
    root.protocol("WM_DELETE_WINDOW", lambda: (_cleanup(app), root.destroy()))
    root.mainloop()


def _cleanup(app: AgeDetectionApp):
    """Release resources before exit."""
    if app.webcam_running:
        app._stop_webcam()


if __name__ == "__main__":
    main()
