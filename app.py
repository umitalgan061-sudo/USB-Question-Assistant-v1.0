import queue
import threading
import time
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from pathlib import Path
from PIL import Image, ImageTk, ImageGrab
from core import TripleClick, recognize, solve

ROOT = Path(__file__).resolve().parent

class App:
    def __init__(self, root):
        self.root = root
        root.title('USB Question Assistant — Alıştırma modu')
        root.geometry('1000x800')
        self.image = self.photo = self.question = self.answer = None
        self.scale = 1
        self.busy = False
        self.clicks = TripleClick()
        self.events = queue.Queue()
        self.status = tk.StringVar(value='Hazır. İzinli bir alıştırma görüntüsü yükleyin.')
        self.model = tk.StringVar(value='qwen2.5:7b')
        bar = ttk.Frame(root, padding=10); bar.pack(fill='x')
        ttk.Button(bar,text='Görüntü aç',command=self.open_image).pack(side='left',padx=3)
        ttk.Button(bar,text='Panodan al',command=self.from_clipboard).pack(side='left',padx=3)
        ttk.Button(bar,text='Soruyu çöz',command=self.start).pack(side='left',padx=3)
        ttk.Button(bar,text='Öneriyi işaretle',command=self.highlight).pack(side='left',padx=3)
        ttk.Label(bar,text='Yerel model:').pack(side='left',padx=6)
        ttk.Entry(bar,textvariable=self.model,width=20).pack(side='left')
        ttk.Label(root,text='Win+Shift+S ile tek bir soruyu kırpın, ardından Panodan al. Önizlemede üç sağ tıklama da analizi başlatır.',wraplength=940,padding=8).pack(fill='x')
        self.canvas = tk.Canvas(root,background='#eeeeee',highlightthickness=0); self.canvas.pack(fill='both',expand=True,padx=10)
        self.canvas.bind('<Button-3>',self.on_click)
        self.canvas.bind('<Configure>',lambda e:self.render())
        self.output = tk.Text(root,height=10,wrap='word'); self.output.pack(fill='x',padx=10,pady=8); self.output.configure(state='disabled')
        ttk.Label(root,textvariable=self.status,wraplength=940,padding=8).pack(fill='x')
        root.after(100,self.poll)
        root.bind('<Escape>',lambda e:self.clear())

    def write(self,text):
        self.output.configure(state='normal'); self.output.delete('1.0','end'); self.output.insert('1.0',text); self.output.configure(state='disabled')

    def clear(self):
        if self.busy:
            self.status.set('Analiz bitene kadar bekleyin; pencereyi kapatabilirsiniz.'); return
        self.image=self.photo=self.question=self.answer=None; self.canvas.delete('all'); self.write(''); self.status.set('Temizlendi.')

    def load(self,image):
        if self.busy: return
        if image.width*image.height > 25_000_000: raise ValueError('Görüntü çok büyük. Tek soru kırpın.')
        self.clicks=TripleClick(); self.image=image.convert('RGB'); self.question=self.answer=None; self.write(''); self.render(); self.status.set('Görüntü hazır. Soruyu çöz düğmesini kullanın veya önizlemeye üç kez sağ tıklayın.')

    def open_image(self):
        if self.busy: return
        file=filedialog.askopenfilename(filetypes=[('Görüntüler','*.png *.jpg *.jpeg *.bmp *.webp')])
        if not file: return
        try:
            with Image.open(file) as img: self.load(img)
        except Exception as ex: messagebox.showerror('Görüntü',str(ex))

    def from_clipboard(self):
        if self.busy: return
        try:
            image=ImageGrab.grabclipboard()
            if not isinstance(image,Image.Image): raise ValueError('Panoda görüntü yok. Önce ekran alıntısı oluşturun.')
            self.load(image)
        except Exception as ex: messagebox.showerror('Pano',str(ex))

    def render(self):
        self.canvas.delete('all')
        if self.image is None:return
        self.scale=min(max(1,self.canvas.winfo_width()-8)/self.image.width,max(1,self.canvas.winfo_height()-8)/self.image.height,1)
        size=tuple(max(1,round(s*self.scale)) for s in self.image.size)
        self.photo=ImageTk.PhotoImage(self.image.resize(size,Image.Resampling.LANCZOS)); self.canvas.create_image(4,4,anchor='nw',image=self.photo)
        if self.answer and self.question and self.answer.choice:
            box=next(c.box for c in self.question.choices if c.letter==self.answer.choice)
            self.canvas.create_rectangle(*(4+v*self.scale for v in box),outline='#188038',width=3)

    def on_click(self,event):
        if self.clicks.feed(time.monotonic()): self.start()
        return 'break'

    def start(self):
        if self.busy or self.image is None:return
        model=self.model.get().strip()
        if not model: self.status.set('Model adı girin.');return
        self.busy=True;self.answer=self.question=None;self.render();self.write(''); self.status.set('OCR ve yerel model analizi sürüyor…')
        image=self.image.copy()
        def work():
            try:
                candidates=[ROOT/'tesseract'/'tesseract.exe',Path(r'C:\Program Files\Tesseract-OCR\tesseract.exe')]
                executable=next((str(p) for p in candidates if p.is_file()),None)
                question=recognize(image,executable=executable)
                self.events.put(('question',question))
                answer=solve(question,model)
                self.events.put(('answer',answer))
            except Exception as ex:self.events.put(('error',str(ex)))
        threading.Thread(target=work,daemon=True).start()

    def poll(self):
        try:
            while True:
                kind,value=self.events.get_nowait()
                if kind=='question':
                    self.question=value;self.write(value.text+'\n\n'+'\n'.join(f'{c.letter}. {c.text}' for c in value.choices))
                elif kind=='answer':
                    self.busy=False;self.answer=value;self.render();self.output.configure(state='normal');self.output.insert('end','\n\nÖneri: '+(value.choice or 'Belirsiz')+'\n'+value.explanation+'\nModel yanılabilir; sonucu doğrulayın.');self.output.configure(state='disabled');self.status.set('Analiz tamamlandı. Öneriyi kontrol edin.')
                elif kind=='error':
                    self.busy=False;self.status.set('Analiz başarısız: '+value)
        except queue.Empty:pass
        self.root.after(100,self.poll)

    def highlight(self):
        if not self.answer or not self.answer.choice or not self.question:return
        self.render();box=next(c.box for c in self.question.choices if c.letter==self.answer.choice)
        x=round(4+(box[0]+box[2])*self.scale/2); y=round(4+(box[1]+box[3])*self.scale/2)
        self.canvas.create_oval(x-7,y-7,x+7,y+7,outline='#e87500',width=3)
        # The marker stays in the visible preview; no system-wide pointer or clicks.
        self.status.set('Önerilen seçenek önizlemede işaretlendi.')


if __name__=='__main__':
    root=tk.Tk();App(root);root.mainloop()