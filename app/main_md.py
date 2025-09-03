from kivymd.app import MDApp
from kivy.lang import Builder
from kivy.properties import ObjectProperty, ListProperty, BooleanProperty
from kivy.graphics.texture import Texture
from kivy.clock import mainthread, Clock
from services.auto_label import AutoLabeler
from services.logo_overlay import LogoOverlay
from PIL import Image as PILImage
import os
import threading

KV = """
<Thumb@MDBoxLayout>:
    path: ''
    processed: False
    orientation: 'vertical'
    size_hint_y: None
    height: dp(140)
    md_bg_color: (0.15,0.15,0.15,0.15) if not root.processed else (0.1,0.6,0.1,0.2)
    FitImage:
        id: img
        source: ''
        allow_stretch: True
        keep_ratio: True
    MDLabel:
        text: ('DONE' if root.processed else 'PENDING')
        theme_text_color: 'Secondary'
        halign: 'center'
        font_style: 'Caption'

MDScreen:
    name: 'root'
    MDBoxLayout:
        orientation: 'vertical'
        spacing: dp(4)
        padding: dp(8)

        MDTopAppBar:
            title: 'Auto Label Batch'
            elevation: 4
            left_action_items: [
                ['folder', lambda x: app.choose_folder()],
                ['image-edit', lambda x: app.load_logo_dialog()],
            ]
            right_action_items: [
                ['play', lambda x: app.start_batch()],
                ['content-save', lambda x: app.save_all()]
            ]

        MDTextField:
            id: label_input
            hint_text: 'Optional text label'
            text: 'Sample Label'
            mode: 'rectangle'
            size_hint_x: 1
            helper_text_mode: 'on_focus'
            icon_right: 'format-text'

        MDProgressBar:
            id: progress
            value: 0
            opacity: 0
            height: dp(4)
            size_hint_y: None

        ScrollView:
            MDGridLayout:
                id: grid
                cols: 3
                adaptive_height: True
                spacing: dp(8)
                padding: dp(4)

        MDBoxLayout:
            adaptive_height: True
            spacing: dp(8)
            MDLabel:
                id: status
                text: 'Select folder of images'
                halign: 'left'
            MDRectangleFlatButton:
                id: btn_start
                text: 'Add Label'
                on_release: app.start_batch()
                disabled: True
            MDRectangleFlatButton:
                id: btn_save
                text: 'Save All'
                on_release: app.save_all()
                disabled: True
"""


class MaterialApp(MDApp):
    pil_logo = ObjectProperty(allownone=True)
    image_paths = ListProperty([])
    processed = BooleanProperty(False)

    def build(self):
        self.title = 'Auto Label Batch'
        self.theme_cls.primary_palette = 'Blue'
        self.theme_cls.theme_style = 'Light'
        self.labeler = AutoLabeler()
        self.logo_overlay = LogoOverlay()
        return Builder.load_string(KV)

    # Folder selection (multi-image)
    def choose_folder(self):
        from kivymd.uix.filemanager import MDFileManager
        if hasattr(self, '_folder_fm'): return
        def select(path):
            self._folder_fm.close(); self._folder_fm=None
            if os.path.isdir(path):
                self.load_images_from_folder(path)
            else:
                self.toast('Select a folder, not a file')
        def close(*_):
            self._folder_fm.close(); self._folder_fm=None
        self._folder_fm = MDFileManager(select_path=select, exit_manager=close)
        self._folder_fm.show(os.path.expanduser('~'))

    def load_images_from_folder(self, folder):
        exts = {'.png', '.jpg', '.jpeg'}
        paths = []
        for name in sorted(os.listdir(folder)):
            if os.path.splitext(name.lower())[1] in exts:
                paths.append(os.path.join(folder, name))
        self.image_paths = paths
        grid = self.root.ids.grid
        grid.clear_widgets()
        for p in paths:
            self._add_thumb_placeholder(p)
        self.root.ids.status.text = f'Selected {len(paths)} images'
        self.root.ids.btn_start.disabled = not bool(paths)
        self.root.ids.btn_save.disabled = True
        self.processed = False

    def _add_thumb_placeholder(self, path):
        from kivymd.uix.boxlayout import MDBoxLayout
        from kivy.uix.widget import Widget
        thumb = Builder.template('Thumb', path=path, processed=False)
        # Load tiny preview asynchronously
        def load_preview():
            try:
                im = PILImage.open(path).convert('RGBA')
                im.thumbnail((256,256))
                self._update_thumb_texture(thumb, im)
            except Exception:
                pass
        threading.Thread(target=load_preview, daemon=True).start()
        self.root.ids.grid.add_widget(thumb)

    @mainthread
    def _update_thumb_texture(self, thumb, pil_img):
        w, h = pil_img.size
        data = pil_img.tobytes()
        tex = Texture.create(size=(w, h))
        tex.blit_buffer(data, colorfmt='rgba', bufferfmt='ubyte')
        tex.flip_vertical()
        thumb.ids.img.texture = tex

    def load_logo_dialog(self):
        from kivymd.uix.filemanager import MDFileManager
        if hasattr(self, '_logo_fm'): return
        def select(path):
            self._logo_fm.close(); self._logo_fm=None
            try:
                self.pil_logo = PILImage.open(path).convert('RGBA')
                self.toast('Logo loaded')
            except Exception as e:
                self.toast(f'Logo error: {e}')
        def close(*_):
            self._logo_fm.close(); self._logo_fm=None
        self._logo_fm = MDFileManager(select_path=select, exit_manager=close)
        self._logo_fm.show(os.path.expanduser('~'))

    # Batch processing
    def start_batch(self):
        if not self.image_paths:
            self.toast('No images selected'); return
        if self.processed:
            self.toast('Already processed; change selection to rerun'); return
        self.root.ids.btn_start.disabled = True
        self.root.ids.btn_save.disabled = True
        self.root.ids.progress.opacity = 1
        self.root.ids.progress.value = 0
        self.root.ids.status.text = 'Processing...'
        self._queue = list(self.image_paths)
        self._done = 0
        Clock.schedule_once(self._process_next, 0)

    def _process_next(self, *_):
        if not self._queue:
            self._finish_batch()
            return
        path = self._queue.pop(0)
        try:
            im = PILImage.open(path).convert('RGBA')
            text = self.root.ids.label_input.text.strip()
            if text:
                im = self.labeler.add_label(im, text)
            if self.pil_logo:
                im = self.logo_overlay.overlay_logo(im, self.pil_logo)
            # update thumb
            for child in self.root.ids.grid.children:
                if getattr(child, 'path', None) == path:
                    child.processed = True
                    small = im.copy()
                    small.thumbnail((256,256))
                    self._update_thumb_texture(child, small)
                    break
            # store processed image (in-memory list)
            if not hasattr(self, '_processed_images'):
                self._processed_images = {}
            self._processed_images[path] = im
        except Exception as e:
            self.toast(f'Err: {os.path.basename(path)}')
        self._done += 1
        progress = (self._done / len(self.image_paths)) * 100
        self.root.ids.progress.value = progress
        self.root.ids.status.text = f'{self._done}/{len(self.image_paths)} processed'
        # schedule next slice to keep UI responsive
        Clock.schedule_once(self._process_next, 0)

    def _finish_batch(self):
        self.root.ids.progress.opacity = 0
        self.root.ids.status.text = 'Done'
        self.root.ids.btn_save.disabled = False
        self.processed = True

    def save_all(self):
        if not getattr(self, '_processed_images', None):
            self.toast('Nothing to save')
            return
        out_dir = os.path.join(os.getcwd(), 'output_batch')
        os.makedirs(out_dir, exist_ok=True)
        saved = 0
        for orig_path, img in self._processed_images.items():
            base = os.path.splitext(os.path.basename(orig_path))[0]
            out_path = os.path.join(out_dir, f'{base}_labeled.png')
            try:
                img.save(out_path)
                self._scan_media(out_path)
                saved += 1
            except Exception:
                pass
        self.toast(f'Saved {saved} images')

    def _scan_media(self, path):
        # Attempt Android media scanner so files appear in gallery
        try:
            from jnius import autoclass
            PythonActivity = autoclass('org.kivy.android.PythonActivity')
            MediaScannerConnection = autoclass('android.media.MediaScannerConnection')
            MediaScannerConnection.scanFile(PythonActivity.mActivity, [path], None, None)
        except Exception:
            pass

    def toast(self, msg):
        from kivymd.toast import toast
        toast(msg)

if __name__ == '__main__':
    MaterialApp().run()
