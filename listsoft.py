import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog, scrolledtext
import os
from datetime import datetime

try:
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    from reportlab.lib.enums import TA_LEFT, TA_CENTER
    from reportlab.lib import colors
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

try:
    from PIL import Image, ImageDraw, ImageFont
    import textwrap
    PNG_AVAILABLE = True
except ImportError:
    PNG_AVAILABLE = False

class BusinessListManager:
    def __init__(self, root):
        self.root = root
        self.root.title("Business List Manager - TXT Edition")
        self.root.geometry("1000x700")
        self.root.configure(bg='#f0f0f0')
        
        # Directory di salvataggio
        self.SAVE_DIR = "business_lists"
        if not os.path.exists(self.SAVE_DIR):
            os.makedirs(self.SAVE_DIR)
        
        # Carica i dati
        self.lists = self.load_lists()
        self.current_list = None
        
        # Stile business
        self.setup_styles()
        self.create_widgets()
        self.refresh_list_display()
        
    def setup_styles(self):
        self.style = ttk.Style()
        self.style.configure('Business.TButton', font=('Segoe UI', 10), padding=8)
        self.style.configure('Title.TLabel', font=('Segoe UI', 18, 'bold'), background='#f0f0f0')
        self.style.configure('Header.TLabel', font=('Segoe UI', 12, 'bold'), background='#f0f0f0')
        self.style.configure('Success.TLabel', font=('Segoe UI', 10), background='#f0f0f0', foreground='green')
        
    def get_list_filename(self, list_name):
        """Genera il nome del file TXT per una lista"""
        safe_name = "".join(c for c in list_name if c.isalnum() or c in (' ', '-', '_')).rstrip()
        return os.path.join(self.SAVE_DIR, f"{safe_name}.txt")
    
    def load_lists(self):
        """Carica tutte le liste dai file TXT"""
        lists = {}
        if os.path.exists(self.SAVE_DIR):
            for filename in os.listdir(self.SAVE_DIR):
                if filename.endswith('.txt'):
                    list_name = filename[:-4]  # Rimuove .txt
                    filepath = os.path.join(self.SAVE_DIR, filename)
                    try:
                        with open(filepath, 'r', encoding='utf-8') as f:
                            lines = f.readlines()
                        
                        items = []
                        for line in lines:
                            line = line.strip()
                            if line and not line.startswith('#'):
                                # Gestione elementi completati [x] e non completati [ ]
                                if line.startswith('[x] ') or line.startswith('[X] '):
                                    items.append({
                                        'text': line[4:],
                                        'completed': True,
                                        'raw': line
                                    })
                                elif line.startswith('[ ] '):
                                    items.append({
                                        'text': line[4:],
                                        'completed': False,
                                        'raw': line
                                    })
                                else:
                                    items.append({
                                        'text': line,
                                        'completed': False,
                                        'raw': line
                                    })
                        lists[list_name] = items
                    except Exception as e:
                        print(f"Errore nel caricamento di {filename}: {e}")
        return lists
    
    def save_list_to_txt(self, list_name, items):
        """Salva una lista in file TXT"""
        filename = self.get_list_filename(list_name)
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(f"# Lista: {list_name}\n")
                f.write(f"# Creata: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write("# Formato: [ ] = da fare, [x] = completato\n")
                f.write("#" + "="*50 + "\n\n")
                
                for item in items:
                    if isinstance(item, dict):
                        status = "[x]" if item.get('completed', False) else "[ ]"
                        f.write(f"{status} {item['text']}\n")
                    else:
                        f.write(f"[ ] {item}\n")
            return True
        except Exception as e:
            messagebox.showerror("Errore", f"Impossibile salvare la lista: {e}")
            return False

    def create_empty_txt_document(self):
        """Crea un nuovo documento TXT vuoto"""
        doc_name = simpledialog.askstring("Crea Documento TXT", 
                                         "Nome del nuovo documento TXT:",
                                         initialvalue="Nuovo_Documento")
        
        if doc_name and doc_name.strip():
            # Assicurati che il nome finisca con .txt
            if not doc_name.lower().endswith('.txt'):
                doc_name += '.txt'
            
            filename = filedialog.asksaveasfilename(
                defaultextension=".txt",
                filetypes=[("File di testo", "*.txt"), ("Tutti i file", "*.*")],
                title="Salva documento TXT",
                initialfile=doc_name
            )
            
            if filename:
                try:
                    with open(filename, 'w', encoding='utf-8') as f:
                        f.write(f"# Documento: {os.path.basename(filename)}\n")
                        f.write(f"# Creata: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                        f.write("#" + "="*50 + "\n\n")
                        f.write("Inserisci qui il tuo contenuto...\n")
                    
                    self.update_status(f"Documento TXT creato: {os.path.basename(filename)}")
                    messagebox.showinfo("Successo", f"Documento TXT creato con successo:\n{filename}")
                    
                    # Chiedi se aprire il documento
                    if messagebox.askyesno("Apri Documento", "Vuoi aprire il documento per modificarlo?"):
                        os.startfile(filename)  # Windows
                        # Su macOS: os.system(f"open {filename}")
                        # Su Linux: os.system(f"xdg-open {filename}")
                        
                except Exception as e:
                    messagebox.showerror("Errore", f"Impossibile creare il documento: {e}")
    
    def export_to_pdf(self):
        """Esporta la lista corrente in formato PDF"""
        if not hasattr(self, 'current_list') or not self.current_list:
            messagebox.showwarning("Attenzione", "Seleziona prima una lista da esportare in PDF!")
            return
            
        if not PDF_AVAILABLE:
            messagebox.showwarning("Funzionalità non disponibile", 
                                 "La libreria ReportLab non è installata.\n\n"
                                 "Per esportare in PDF, installa la libreria con:\n"
                                 "pip install reportlab")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF Document", "*.pdf")],
            title=f"Esporta lista '{self.current_list}' in PDF",
            initialfile=f"{self.current_list}.pdf"
        )
        
        if not filename:
            return
            
        try:
            # Crea il documento PDF
            doc = SimpleDocTemplate(filename, pagesize=A4, topMargin=30, bottomMargin=30)
            styles = getSampleStyleSheet()
            
            # Stili personalizzati
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=16,
                spaceAfter=30,
                alignment=TA_CENTER,
                textColor=colors.darkblue
            )
            
            header_style = ParagraphStyle(
                'CustomHeader',
                parent=styles['Normal'],
                fontSize=10,
                textColor=colors.gray
            )
            
            item_style = ParagraphStyle(
                'CustomItem',
                parent=styles['Normal'],
                fontSize=10,
                leftIndent=10,
                spaceAfter=5
            )
            
            completed_style = ParagraphStyle(
                'CustomCompleted',
                parent=styles['Normal'],
                fontSize=10,
                leftIndent=10,
                textColor=colors.green,
                spaceAfter=5
            )
            
            # Contenuto del PDF
            content = []
            
            # Titolo
            title = Paragraph(f"LISTA: {self.current_list}", title_style)
            content.append(title)
            
            # Informazioni
            date_info = Paragraph(f"Data di esportazione: {datetime.now().strftime('%d/%m/%Y %H:%M')}", header_style)
            content.append(date_info)
            
            total_items = len(self.lists[self.current_list])
            completed_items = sum(1 for item in self.lists[self.current_list] 
                                if isinstance(item, dict) and item.get('completed', False))
            stats_info = Paragraph(f"Elementi: {completed_items}/{total_items} completati ({completed_items/total_items*100:.1f}%)", header_style)
            content.append(stats_info)
            
            content.append(Spacer(1, 20))
            
            # Elementi della lista
            for i, item in enumerate(self.lists[self.current_list], 1):
                if isinstance(item, dict):
                    text = item['text']
                    completed = item.get('completed', False)
                else:
                    text = item
                    completed = False
                
                status = "✓ COMPLETATO" if completed else "◯ DA FARE"
                item_text = f"<b>{i}.</b> [{status}] {text}"
                
                if completed:
                    paragraph = Paragraph(item_text, completed_style)
                else:
                    paragraph = Paragraph(item_text, item_style)
                
                content.append(paragraph)
            
            # Genera il PDF
            doc.build(content)
            
            self.update_status(f"Lista '{self.current_list}' esportata in PDF!")
            messagebox.showinfo("Esportazione PDF", 
                              f"Lista esportata con successo in formato PDF!\n\n"
                              f"File: {filename}")
            
            # Chiedi se aprire il PDF
            if messagebox.askyesno("Apri PDF", "Vuoi aprire il file PDF?"):
                if os.name == 'nt':  # Windows
                    os.startfile(filename)
                elif os.name == 'posix':  # macOS o Linux
                    os.system(f'open "{filename}"' if sys.platform == 'darwin' else f'xdg-open "{filename}"')
                    
        except Exception as e:
            messagebox.showerror("Errore", f"Impossibile esportare in PDF: {e}")

    def export_to_png(self):
        """Esporta la lista corrente in formato PNG"""
        if not hasattr(self, 'current_list') or not self.current_list:
            messagebox.showwarning("Attenzione", "Seleziona prima una lista da esportare in PNG!")
            return
            
        if not PNG_AVAILABLE:
            messagebox.showwarning("Funzionalità non disponibile", 
                                 "La libreria Pillow (PIL) non è installata.\n\n"
                                 "Per esportare in PNG, installa la libreria con:\n"
                                 "pip install Pillow")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG Image", "*.png"), ("Tutti i file", "*.*")],
            title=f"Esporta lista '{self.current_list}' in PNG",
            initialfile=f"{self.current_list}.png"
        )
        
        if not filename:
            return
            
        try:
            # Configurazione dell'immagine
            width = 800
            margin = 40
            line_height = 30
            title_font_size = 24
            header_font_size = 14
            item_font_size = 12
            
            # Calcola l'altezza necessaria
            total_items = len(self.lists[self.current_list])
            height = margin * 2 + line_height * 4 + total_items * line_height
            
            # Crea l'immagine
            img = Image.new('RGB', (width, height), color='white')
            draw = ImageDraw.Draw(img)
            
            # Carica i font (usa font di default se non disponibili)
            try:
                title_font = ImageFont.truetype("arial.ttf", title_font_size)
                header_font = ImageFont.truetype("arial.ttf", header_font_size)
                item_font = ImageFont.truetype("arial.ttf", item_font_size)
            except:
                # Fallback su font di default
                title_font = ImageFont.load_default()
                header_font = ImageFont.load_default()
                item_font = ImageFont.load_default()
            
            # Titolo
            title = f"LISTA: {self.current_list}"
            draw.text((margin, margin), title, fill='black', font=title_font)
            
            # Informazioni
            date_info = f"Data di esportazione: {datetime.now().strftime('%d/%m/%Y %H:%M')}"
            draw.text((margin, margin + line_height), date_info, fill='gray', font=header_font)
            
            total_items = len(self.lists[self.current_list])
            completed_items = sum(1 for item in self.lists[self.current_list] 
                                if isinstance(item, dict) and item.get('completed', False))
            stats_info = f"Elementi: {completed_items}/{total_items} completati ({completed_items/total_items*100:.1f}%)"
            draw.text((margin, margin + line_height * 2), stats_info, fill='gray', font=header_font)
            
            # Linea separatrice
            separator_y = margin + line_height * 3 + 10
            draw.line([(margin, separator_y), (width - margin, separator_y)], fill='black', width=1)
            
            # Elementi della lista
            y_position = separator_y + 20
            
            for i, item in enumerate(self.lists[self.current_list], 1):
                if isinstance(item, dict):
                    text = item['text']
                    completed = item.get('completed', False)
                else:
                    text = item
                    completed = False
                
                status = "✓ COMPLETATO" if completed else "◯ DA FARE"
                item_text = f"{i}. [{status}] {text}"
                
                # Colore in base allo stato
                color = 'green' if completed else 'black'
                
                # Gestione testo lungo con textwrap
                wrapped_lines = textwrap.wrap(item_text, width=80)
                for line in wrapped_lines:
                    draw.text((margin, y_position), line, fill=color, font=item_font)
                    y_position += line_height - 5
                
                y_position += 5  # Spazio aggiuntivo tra elementi
            
            # Salva l'immagine
            img.save(filename, 'PNG')
            
            self.update_status(f"Lista '{self.current_list}' esportata in PNG!")
            messagebox.showinfo("Esportazione PNG", 
                              f"Lista esportata con successo in formato PNG!\n\n"
                              f"File: {filename}")
            
            # Chiedi se aprire l'immagine
            if messagebox.askyesno("Apri PNG", "Vuoi aprire il file PNG?"):
                if os.name == 'nt':  # Windows
                    os.startfile(filename)
                elif os.name == 'posix':  # macOS o Linux
                    import sys
                    os.system(f'open "{filename}"' if sys.platform == 'darwin' else f'xdg-open "{filename}"')
                    
        except Exception as e:
            messagebox.showerror("Errore", f"Impossibile esportare in PNG: {e}")
    
    def create_widgets(self):
        # Frame principale
        main_frame = ttk.Frame(self.root, padding="15")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configurazione grid
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        # Titolo e pulsanti top
        title_frame = ttk.Frame(main_frame)
        title_frame.grid(row=0, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 20))
        title_frame.columnconfigure(0, weight=1)
        
        title_label = ttk.Label(title_frame, text="📊 Business List Manager - TXT", style='Title.TLabel')
        title_label.grid(row=0, column=0, sticky=tk.W)
        
        # Pulsanti azione rapida
        action_frame = ttk.Frame(title_frame)
        action_frame.grid(row=0, column=1, sticky=tk.E)
        
        ttk.Button(action_frame, text="📄 Nuovo TXT", 
                  command=self.create_empty_txt_document, style='Business.TButton').pack(side=tk.RIGHT, padx=(5, 0))
        ttk.Button(action_frame, text="🖼️ Esporta PNG", 
                  command=self.export_to_png, style='Business.TButton').pack(side=tk.RIGHT, padx=5)
        ttk.Button(action_frame, text="📊 Esporta PDF", 
                  command=self.export_to_pdf, style='Business.TButton').pack(side=tk.RIGHT, padx=5)
        ttk.Button(action_frame, text="💾 Salva Tutto", 
                  command=self.save_all, style='Business.TButton').pack(side=tk.RIGHT, padx=5)
        ttk.Button(action_frame, text="📤 Esporta", 
                  command=self.export_list, style='Business.TButton').pack(side=tk.RIGHT, padx=5)
        ttk.Button(action_frame, text="📥 Importa", 
                  command=self.import_list, style='Business.TButton').pack(side=tk.RIGHT, padx=5)
        
        # Frame centrale
        center_frame = ttk.Frame(main_frame)
        center_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 15))
        
        # Input nuova lista
        ttk.Label(center_frame, text="Crea Nuova Lista:", style='Header.TLabel').pack(side=tk.LEFT, padx=(0, 10))
        self.new_list_var = tk.StringVar()
        new_list_entry = ttk.Entry(center_frame, textvariable=self.new_list_var, width=30, font=('Segoe UI', 10))
        new_list_entry.pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(center_frame, text="➕ Crea Lista", 
                  command=self.create_new_list, style='Business.TButton').pack(side=tk.LEFT)
        
        # Frame contenuto principale
        content_frame = ttk.Frame(main_frame)
        content_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S))
        content_frame.columnconfigure(1, weight=1)
        content_frame.rowconfigure(0, weight=1)
        
        # Frame sinistro - Gestione liste
        left_frame = ttk.LabelFrame(content_frame, text="📋 Liste Business", padding="12")
        left_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 10))
        left_frame.columnconfigure(0, weight=1)
        left_frame.rowconfigure(2, weight=1)
        
        # Pulsanti gestione liste
        list_buttons_frame = ttk.Frame(left_frame)
        list_buttons_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        ttk.Button(list_buttons_frame, text="✏️ Rinomina", 
                  command=self.rename_list, style='Business.TButton').pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 2))
        ttk.Button(list_buttons_frame, text="🗑️ Elimina", 
                  command=self.delete_list, style='Business.TButton').pack(side=tk.LEFT, fill=tk.X, expand=True, padx=2)
        ttk.Button(list_buttons_frame, text="📊 Stats", 
                  command=self.show_stats, style='Business.TButton').pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(2, 0))
        
        # Lista delle liste
        ttk.Label(left_frame, text="Liste Esistenti:", style='Header.TLabel').grid(row=1, column=0, sticky=tk.W, pady=(10, 5))
        
        list_container = ttk.Frame(left_frame)
        list_container.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        list_container.columnconfigure(0, weight=1)
        list_container.rowconfigure(0, weight=1)
        
        self.lists_treeview = ttk.Treeview(list_container, columns=('count', 'date'), show='tree headings', height=15)
        self.lists_treeview.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configura colonne liste
        self.lists_treeview.heading('#0', text='Nome Lista')
        self.lists_treeview.column('#0', width=200, anchor='w')
        
        self.lists_treeview.heading('count', text='Elementi')
        self.lists_treeview.column('count', width=80, anchor='center')
        
        self.lists_treeview.heading('date', text='Modifica')
        self.lists_treeview.column('date', width=120, anchor='center')
        
        # Bind selezione lista
        self.lists_treeview.bind('<<TreeviewSelect>>', self.on_list_select)
        
        # Frame destro - Gestione elementi
        right_frame = ttk.LabelFrame(content_frame, text="📝 Gestione Elementi", padding="12")
        right_frame.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S))
        right_frame.columnconfigure(0, weight=1)
        right_frame.rowconfigure(2, weight=1)
        
        # Pulsanti gestione elementi
        elements_buttons_frame = ttk.Frame(right_frame)
        elements_buttons_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        elements_buttons_frame.columnconfigure(0, weight=1)
        elements_buttons_frame.columnconfigure(1, weight=1)
        
        ttk.Button(elements_buttons_frame, text="➕ Aggiungi Multipli", 
                  command=self.add_multiple_items, style='Business.TButton').grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 5))
        ttk.Button(elements_buttons_frame, text="✏️ Modifica Elemento", 
                  command=self.edit_item, style='Business.TButton').grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(5, 0))
        
        ttk.Button(elements_buttons_frame, text="🗑️ Elimina Elemento", 
                  command=self.delete_item, style='Business.TButton').grid(row=1, column=0, sticky=(tk.W, tk.E), padx=(0, 5), pady=(5, 0))
        ttk.Button(elements_buttons_frame, text="✅ Segna Completato", 
                  command=self.toggle_completed, style='Business.TButton').grid(row=1, column=1, sticky=(tk.W, tk.E), padx=(5, 0), pady=(5, 0))
        
        # Input elemento rapido
        quick_add_frame = ttk.Frame(right_frame)
        quick_add_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(10, 5))
        quick_add_frame.columnconfigure(0, weight=1)
        
        ttk.Label(quick_add_frame, text="Aggiunta Rapida:", style='Header.TLabel').grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        
        quick_input_frame = ttk.Frame(quick_add_frame)
        quick_input_frame.grid(row=1, column=0, sticky=(tk.W, tk.E))
        quick_input_frame.columnconfigure(0, weight=1)
        
        self.quick_item_var = tk.StringVar()
        self.quick_item_entry = ttk.Entry(quick_input_frame, textvariable=self.quick_item_var, font=('Segoe UI', 10))
        self.quick_item_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 5))
        self.quick_item_entry.bind('<Return>', lambda e: self.quick_add_item())
        
        ttk.Button(quick_input_frame, text="Aggiungi", 
                  command=self.quick_add_item, style='Business.TButton').grid(row=0, column=1)
        
        # Lista elementi
        items_container = ttk.Frame(right_frame)
        items_container.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(10, 0))
        items_container.columnconfigure(0, weight=1)
        items_container.rowconfigure(0, weight=1)
        
        # Treeview per elementi
        columns = ('completed', 'item')
        self.items_treeview = ttk.Treeview(items_container, columns=columns, show='tree headings', height=15)
        self.items_treeview.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configura colonne elementi
        self.items_treeview.heading('#0', text='')
        self.items_treeview.column('#0', width=0, stretch=False)
        
        self.items_treeview.heading('completed', text='Stato')
        self.items_treeview.column('completed', width=80, anchor='center')
        
        self.items_treeview.heading('item', text='Elemento')
        self.items_treeview.column('item', width=400, anchor='w')
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(items_container, orient=tk.VERTICAL, command=self.items_treeview.yview)
        v_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.items_treeview.configure(yscrollcommand=v_scrollbar.set)
        
        # Status bar
        status_frame = ttk.Frame(main_frame)
        status_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(15, 0))
        
        self.status_label = ttk.Label(status_frame, text="Pronto - Seleziona una lista per iniziare", background='#f0f0f0')
        self.status_label.pack(side=tk.LEFT)
        
        self.stats_label = ttk.Label(status_frame, text="", style='Success.TLabel')
        self.stats_label.pack(side=tk.RIGHT)
    
    def refresh_list_display(self):
        """Aggiorna la visualizzazione delle liste"""
        self.lists_treeview.delete(*self.lists_treeview.get_children())
        for list_name in sorted(self.lists.keys()):
            item_count = len(self.lists[list_name])
            # Trova data modifica file
            filepath = self.get_list_filename(list_name)
            if os.path.exists(filepath):
                mod_time = datetime.fromtimestamp(os.path.getmtime(filepath)).strftime('%d/%m/%Y')
            else:
                mod_time = "N/A"
            
            self.lists_treeview.insert('', 'end', text=list_name, 
                                     values=(item_count, mod_time))
    
    def on_list_select(self, event):
        """Gestisce la selezione di una lista"""
        selection = self.lists_treeview.selection()
        if selection:
            list_name = self.lists_treeview.item(selection[0])['text']
            self.display_list_items(list_name)
            self.current_list = list_name
            self.update_status(f"Lista selezionata: {list_name}")
            self.update_stats()
    
    def display_list_items(self, list_name):
        """Mostra gli elementi della lista selezionata"""
        self.items_treeview.delete(*self.items_treeview.get_children())
        if list_name in self.lists:
            for item_data in self.lists[list_name]:
                if isinstance(item_data, dict):
                    item_text = item_data.get('text', '')
                    completed = item_data.get('completed', False)
                else:
                    item_text = item_data
                    completed = False
                
                status = "✅ Completato" if completed else "⏳ In corso"
                self.items_treeview.insert('', 'end', values=(status, item_text))
    
    def create_new_list(self):
        """Crea una nuova lista"""
        list_name = self.new_list_var.get().strip()
        if not list_name:
            messagebox.showwarning("Attenzione", "Inserisci un nome per la lista!")
            return
        
        if list_name not in self.lists:
            self.lists[list_name] = []
            if self.save_list_to_txt(list_name, []):
                self.new_list_var.set("")
                self.refresh_list_display()
                self.update_status(f"Lista '{list_name}' creata con successo")
                messagebox.showinfo("Successo", f"Lista '{list_name}' creata e salvata in TXT!")
        else:
            messagebox.showerror("Errore", "Una lista con questo nome esiste già!")
    
    def rename_list(self):
        """Rinomina una lista esistente"""
        selection = self.lists_treeview.selection()
        if not selection:
            messagebox.showwarning("Attenzione", "Seleziona una lista da rinominare!")
            return
        
        old_name = self.lists_treeview.item(selection[0])['text']
        new_name = simpledialog.askstring("Rinomina Lista", 
                                         f"Nuovo nome per '{old_name}':", 
                                         initialvalue=old_name)
        
        if new_name and new_name.strip() and new_name != old_name:
            if new_name not in self.lists:
                # Rinomina il file
                old_file = self.get_list_filename(old_name)
                new_file = self.get_list_filename(new_name)
                
                if os.path.exists(old_file):
                    os.rename(old_file, new_file)
                
                self.lists[new_name] = self.lists.pop(old_name)
                self.refresh_list_display()
                self.update_status(f"Lista rinominata da '{old_name}' a '{new_name}'")
            else:
                messagebox.showerror("Errore", "Una lista con questo nome esiste già!")
    
    def delete_list(self):
        """Elimina una lista"""
        selection = self.lists_treeview.selection()
        if not selection:
            messagebox.showwarning("Attenzione", "Seleziona una lista da eliminare!")
            return
        
        list_name = self.lists_treeview.item(selection[0])['text']
        if messagebox.askyesno("Conferma Eliminazione", 
                              f"Sei sicuro di voler eliminare la lista '{list_name}'?\nAnche il file TXT verrà eliminato."):
            # Elimina il file
            filepath = self.get_list_filename(list_name)
            if os.path.exists(filepath):
                os.remove(filepath)
            
            del self.lists[list_name]
            self.refresh_list_display()
            self.items_treeview.delete(*self.items_treeview.get_children())
            self.update_status(f"Lista '{list_name}' eliminata")
    
    def quick_add_item(self):
        """Aggiunge rapidamente un elemento tramite input rapido"""
        if not hasattr(self, 'current_list') or not self.current_list:
            messagebox.showwarning("Attenzione", "Seleziona prima una lista!")
            return
        
        item_text = self.quick_item_var.get().strip()
        if not item_text:
            return
        
        item_data = {
            'text': item_text,
            'completed': False
        }
        
        self.lists[self.current_list].append(item_data)
        if self.save_list_to_txt(self.current_list, self.lists[self.current_list]):
            self.quick_item_var.set("")
            self.display_list_items(self.current_list)
            self.refresh_list_display()
            self.update_status(f"Elemento aggiunto a '{self.current_list}'")
            self.update_stats()
    
    def add_multiple_items(self):
        """Apre una finestra per aggiungere più elementi contemporaneamente"""
        if not hasattr(self, 'current_list') or not self.current_list:
            messagebox.showwarning("Attenzione", "Seleziona prima una lista!")
            return
        
        # Crea una finestra di dialogo per l'aggiunta multipla
        dialog = tk.Toplevel(self.root)
        dialog.title(f"Aggiungi Elementi Multipli - {self.current_list}")
        dialog.geometry("600x500")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Frame principale
        main_frame = ttk.Frame(dialog, padding="15")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Istruzioni
        instructions = ttk.Label(main_frame, 
                               text="Inserisci gli elementi (uno per riga):\nPuoi incollare un elenco da Excel o altri programmi",
                               style='Header.TLabel')
        instructions.pack(pady=(0, 10))
        
        # Area di testo per gli elementi
        text_frame = ttk.Frame(main_frame)
        text_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        
        text_area = scrolledtext.ScrolledText(text_frame, wrap=tk.WORD, width=60, height=20, 
                                            font=('Consolas', 10))
        text_area.pack(fill=tk.BOTH, expand=True)
        text_area.focus_set()
        
        # Frame pulsanti
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X)
        
        ttk.Button(button_frame, text="Annulla", 
                  command=dialog.destroy, style='Business.TButton').pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="Aggiungi Tutti", 
                  command=lambda: self.process_multiple_items(text_area, dialog), 
                  style='Business.TButton').pack(side=tk.RIGHT)
    
    def process_multiple_items(self, text_area, dialog):
        """Processa e aggiunge tutti gli elementi dalla text area"""
        text_content = text_area.get("1.0", tk.END).strip()
        if not text_content:
            messagebox.showwarning("Attenzione", "Inserisci almeno un elemento!")
            return
        
        lines = text_content.split('\n')
        added_count = 0
        
        for line in lines:
            line = line.strip()
            if line:  # Ignora le righe vuote
                item_data = {
                    'text': line,
                    'completed': False
                }
                self.lists[self.current_list].append(item_data)
                added_count += 1
        
        if added_count > 0:
            if self.save_list_to_txt(self.current_list, self.lists[self.current_list]):
                self.display_list_items(self.current_list)
                self.refresh_list_display()
                self.update_status(f"Aggiunti {added_count} elementi a '{self.current_list}'")
                self.update_stats()
                dialog.destroy()
                messagebox.showinfo("Successo", f"Aggiunti {added_count} elementi alla lista!")
        else:
            messagebox.showwarning("Attenzione", "Nessun elemento valido trovato!")
    
    def edit_item(self):
        """Modifica un elemento esistente"""
        if not hasattr(self, 'current_list') or not self.current_list:
            messagebox.showwarning("Attenzione", "Seleziona prima una lista!")
            return
        
        selection = self.items_treeview.selection()
        if not selection:
            messagebox.showwarning("Attenzione", "Seleziona un elemento da modificare!")
            return
        
        item_index = self.items_treeview.index(selection[0])
        current_item = self.lists[self.current_list][item_index]
        current_text = current_item['text'] if isinstance(current_item, dict) else current_item
        
        new_text = simpledialog.askstring("Modifica Elemento", 
                                        "Modifica elemento:", 
                                        initialvalue=current_text)
        if new_text and new_text.strip():
            if isinstance(self.lists[self.current_list][item_index], dict):
                self.lists[self.current_list][item_index]['text'] = new_text
            else:
                self.lists[self.current_list][item_index] = new_text
            
            if self.save_list_to_txt(self.current_list, self.lists[self.current_list]):
                self.display_list_items(self.current_list)
                self.update_status("Elemento modificato")
    
    def delete_item(self):
        """Elimina un elemento"""
        if not hasattr(self, 'current_list') or not self.current_list:
            messagebox.showwarning("Attenzione", "Seleziona prima una lista!")
            return
        
        selection = self.items_treeview.selection()
        if not selection:
            messagebox.showwarning("Attenzione", "Seleziona un elemento da eliminare!")
            return
        
        if messagebox.askyesno("Conferma Eliminazione", "Eliminare l'elemento selezionato?"):
            item_index = self.items_treeview.index(selection[0])
            del self.lists[self.current_list][item_index]
            
            if self.save_list_to_txt(self.current_list, self.lists[self.current_list]):
                self.display_list_items(self.current_list)
                self.refresh_list_display()
                self.update_status("Elemento eliminato")
                self.update_stats()
    
    def toggle_completed(self):
        """Segna un elemento come completato/non completato"""
        if not hasattr(self, 'current_list') or not self.current_list:
            messagebox.showwarning("Attenzione", "Seleziona prima una lista!")
            return
        
        selection = self.items_treeview.selection()
        if not selection:
            messagebox.showwarning("Attenzione", "Seleziona un elemento!")
            return
        
        item_index = self.items_treeview.index(selection[0])
        item_data = self.lists[self.current_list][item_index]
        
        # Assicurati che l'elemento sia un dizionario
        if not isinstance(item_data, dict):
            item_data = {'text': item_data, 'completed': False}
            self.lists[self.current_list][item_index] = item_data
        
        # Inverti lo stato completed
        item_data['completed'] = not item_data['completed']
        
        if self.save_list_to_txt(self.current_list, self.lists[self.current_list]):
            self.display_list_items(self.current_list)
            status = "completato" if item_data['completed'] else "in sospeso"
            self.update_status(f"Elemento segnato come {status}")
            self.update_stats()
    
    def update_stats(self):
        """Aggiorna le statistiche nella status bar"""
        if hasattr(self, 'current_list') and self.current_list:
            total_items = len(self.lists[self.current_list])
            completed_items = sum(1 for item in self.lists[self.current_list] 
                                if isinstance(item, dict) and item.get('completed', False))
            percentage = (completed_items / total_items * 100) if total_items > 0 else 0
            self.stats_label.config(text=f"Completati: {completed_items}/{total_items} ({percentage:.1f}%)")
    
    def update_status(self, message):
        """Aggiorna il messaggio di status"""
        self.status_label.config(text=message)
    
    def show_stats(self):
        """Mostra statistiche dettagliate"""
        total_lists = len(self.lists)
        total_items = sum(len(items) for items in self.lists.values())
        
        completed_items = 0
        for list_items in self.lists.values():
            for item in list_items:
                if isinstance(item, dict) and item.get('completed', False):
                    completed_items += 1
        
        stats_text = f"""
📊 Statistiche Business:

• Liste totali: {total_lists}
• Elementi totali: {total_items}
• Elementi completati: {completed_items}
• Elementi in sospeso: {total_items - completed_items}
• Percentuale completamento: {(completed_items/total_items*100) if total_items > 0 else 0:.1f}%

📁 Salvataggio:
• Directory: {os.path.abspath(self.SAVE_DIR)}
• File TXT: {total_lists}
        """
        messagebox.showinfo("Statistiche Business", stats_text)
    
    def save_all(self):
        """Salva tutte le liste"""
        for list_name, items in self.lists.items():
            self.save_list_to_txt(list_name, items)
        self.update_status("Tutte le liste salvate in file TXT!")
        messagebox.showinfo("Salvataggio", f"Tutti i dati salvati in formato TXT nella cartella:\n{os.path.abspath(self.SAVE_DIR)}")
    
    def export_list(self):
        """Esporta una lista in un file TXT esterno"""
        selection = self.lists_treeview.selection()
        if not selection:
            messagebox.showwarning("Attenzione", "Seleziona una lista da esportare!")
            return
        
        list_name = self.lists_treeview.item(selection[0])['text']
        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("File di testo", "*.txt"), ("Tutti i file", "*.*")],
            title=f"Esporta lista '{list_name}'",
            initialfile=f"{list_name}.txt"
        )
        
        if filename:
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(f"LISTA: {list_name}\n")
                    f.write(f"DATA ESPORTAZIONE: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                    f.write("="*50 + "\n\n")
                    
                    for i, item in enumerate(self.lists[list_name], 1):
                        if isinstance(item, dict):
                            status = "✓" if item.get('completed', False) else "◯"
                            f.write(f"{i:2d}. [{status}] {item['text']}\n")
                        else:
                            f.write(f"{i:2d}. [◯] {item}\n")
                
                self.update_status(f"Lista '{list_name}' esportata con successo!")
                messagebox.showinfo("Esportazione", f"Lista esportata in:\n{filename}")
            except Exception as e:
                messagebox.showerror("Errore", f"Impossibile esportare: {e}")
    
    def import_list(self):
        """Importa una lista da un file TXT esterno"""
        filename = filedialog.askopenfilename(
            filetypes=[("File di testo", "*.txt"), ("Tutti i file", "*.*")],
            title="Importa lista da file TXT"
        )
        
        if filename:
            try:
                with open(filename, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Estrai il nome della lista dal filename o dal contenuto
                list_name = os.path.basename(filename).replace('.txt', '')
                
                # Analizza il contenuto
                items = []
                for line in content.split('\n'):
                    line = line.strip()
                    if line and not line.startswith('#') and not line.startswith('LISTA:') and not line.startswith('DATA:'):
                        # Gestione vari formati
                        if line.startswith('[x] ') or line.startswith('[X] '):
                            items.append({'text': line[4:], 'completed': True})
                        elif line.startswith('[ ] '):
                            items.append({'text': line[4:], 'completed': False})
                        elif line.startswith('✓') or '[✓]' in line:
                            # Formato esportazione
                            text = line.split(']', 1)[1].strip() if ']' in line else line[1:].strip()
                            items.append({'text': text, 'completed': True})
                        elif line.startswith('◯') or '[◯]' in line:
                            text = line.split(']', 1)[1].strip() if ']' in line else line[1:].strip()
                            items.append({'text': text, 'completed': False})
                        else:
                            # Linea semplice
                            items.append({'text': line, 'completed': False})
                
                if items:
                    self.lists[list_name] = items
                    if self.save_list_to_txt(list_name, items):
                        self.refresh_list_display()
                        self.update_status(f"Lista '{list_name}' importata con successo!")
                        messagebox.showinfo("Importazione", f"Lista importata con {len(items)} elementi!")
                else:
                    messagebox.showwarning("Attenzione", "Nessun elemento valido trovato nel file!")
                    
            except Exception as e:
                messagebox.showerror("Errore", f"Impossibile importare il file: {e}")

def main():
    root = tk.Tk()
    app = BusinessListManager(root)
    root.mainloop()

if __name__ == "__main__":
    main()