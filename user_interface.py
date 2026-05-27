import threading
import tkinter as tk
from datetime import datetime
from tkinter import ttk, filedialog, messagebox
from tkinter.scrolledtext import ScrolledText
import pandas as pd
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from ttkthemes import ThemedTk
from PIL import Image, ImageTk
import matlab.engine
from run_simulation import run_simulation, required_iterations, estimate_variance

class SimulationUI:
    def __init__(self, root):
        self.root = root
        self.root.geometry("1020x650")
        self.model_path = None
        self.language = 'UA'
        self.results_df = None
        self.cached_variance = None
        self.variance_iterations = None
        self.lang_strings = {
            'UA': {
                'searching_params': "Пошук вхідних та вихідних параметрів у моделі...",
                'window_title': "Система управління імітаційним моделюванням",
                'title': "Управління імітаційним моделюванням",
                'choose_model': "Оберіть модель Simulink",
                'selected': "Обрано:",
                'param': "Оберіть параметр для варіювання",
                'range': "Діапазон значень",
                'from': "Від",
                'to': "До",
                'step': "Крок",
                'start': "Почати моделювання",
                'calc_iterations': "Визначити кількість запусків моделі",
                'iterations': "Кількість запусків моделі",
                'iter_window_title': "Визначення кількості запусків моделі",
                'confidence': "Довірча ймовірність",
                'epsilon': "Допустима похибка ε",
                'win_calculate': "Розрахувати",
                'prob_iter': "Кількість запусків моделі для визначення дисперсії",
                'export': "Експортувати результати",
                'analytics': "Показати аналітику",
                'stop': "Зупинити симуляцію",
                'results': "Результати",
                'logs': "Логи виконання",
                'lang': "Мова",
                'interface_ready': "Інтерфейс готовий",
                'model_selected': "Модель обрана: ",
                'sim_start': "Симуляція параметра {param}: від {start} до {end} крок {step}",
                'export_done': "Результати експортовано у Excel",
                'to_analytics': "Перехід до аналітики",
                'lang_switched': "Мову змінено на українську",
                'error_title': "Помилка",
                'error_range': "Неправильний формат чисел! Будь ласка, введіть числові значення для початку, кінця та кроку.",
                'no_results': "Немає результатів для експорту.",
                'calc_iterations_start': "Розрахунок необхідної кількості ітерацій...",
                'calc_iterations_done': "Необхідна кількість ітерацій: {N}",
                'iteration_error': "Помилка: {err}",
                'constants_found': "Знайдено {n} вхідних параметрів",
                'constants_not_found': "Constant-блоки не знайдені",
                'data_empty': "Дані відсутні або DataFrame порожній",
                'missing_column': "Відсутня колонка {col}",
                'nan_column': "Колонка {col} містить NaN",
                'model_not_selected': "Модель не обрана",
                'invalid_params': "Невірний формат параметрів",
                'graph_result_title': 'Результат залежно від параметра',
                'graph1_xlabel': 'Параметр',
                'graph1_ylabel': 'Результат',
                'optimal_param': "Оптимальний параметр",
                'losses': "Втрати",
                'result': "Оброблено",
                'out_param': "Оберіть вихідний параметр",
                'save_results': "Зберегти результати як...",
                'sim_running': "Симуляція триває...",
                'sim_done': "Симуляцію завершено",
                'graph_is_built': 'Графіки успішно побудовані.',
                'graph_build_error': 'Помилка при побудові графіків',
                'sim_stopped': "Симуляцію зупинено",
                'error_simulation': "Помилка симуляції",
                'starting_sim': "→ {param}={val}, {iterations} ітерацій",
                'simulation_done': "{param}={val} → середній результат = {mean_result:.4f}"
            },
            'ENG': {
                'searching_params': "Searching for input and output parameters in model...",
                'window_title': "Simulation Management System",
                'title': "Simulation Management",
                'choose_model': "Choose Simulink model",
                'selected': "Selected:",
                'param': "Choose parameter to vary",
                'range': "Value range",
                'from': "From",
                'to': "To",
                'step': "Step",
                'start': "Start modelling",
                'calc_iterations': "Determine the number of model runs",
                'iterations': "Number of model runs",
                'iter_window_title': "Determining the number of model runs",
                'confidence': "Confidence level",
                'epsilon': "Allowed error ε",
                'win_calculate': "Calculate",
                'prob_iter': "Number of model runs for variance determination",
                'export': "Export results",
                'analytics': "Show analytics",
                'stop': "Stop Simulation",
                'results': "Results",
                'logs': "Execution log",
                'lang': "Language",
                'interface_ready': "Interface ready",
                'model_selected': "Model selected: ",
                'sim_start': "Simulation of {param}: from {start} to {end}, step {step}",
                'export_done': "Results exported to Excel",
                'to_analytics': "Switched to analytics",
                'lang_switched': "Language switched to English",
                'error_title': "Error",
                'error_range': "Invalid number format! Please enter valid values for start, end, and step.",
                'no_results': "No results to export.",
                'calc_iterations_start': "Calculating required number of iterations...",
                'calc_iterations_done': "Required number of iterations: {N}",
                'iteration_error': "Error: {err}",
                'constants_found': "Found {n} input parameters",
                'constants_not_found': "No Constant blocks found",
                'data_empty': "Data missing or DataFrame empty",
                'missing_column': "Column {col} is missing",
                'nan_column': "Column {col} contains NaN",
                'model_not_selected': "Model not selected",
                'invalid_params': "Invalid parameter format",
                'graph_result_title': 'Result vs Parameter',
                'graph1_xlabel': 'Parameter',
                'graph1_ylabel': 'Result',
                'optimal_param': "Optimal param",
                'losses': "Losses",
                'result': "result",
                'out_param': "Select the output parameter",
                'sim_running': "Simulation in progress...",
                'sim_done': "Simulation completed",
                'graph_is_built': 'Graphs are built successfully.',
                'save_results': "Save results as...",
                'graph_build_error': 'Error while building graphs.',
                'sim_stopped': "Simulation stopped",
                'error_simulation': "Simulation error",
                'starting_sim': "→ {param}={val}, {iterations} iterations",
                'simulation_done': "{param}={val} → mean result = {mean_result:.4f}"
            }
        }

        self.root.title(self.lang_strings[self.language]['window_title'])
        self.setup_ui()

    def reset_variance_cache(self):
        self.cached_variance = None
        self.variance_iterations = None

    def setup_ui(self):
        lang_frame = tk.Frame(self.root)
        lang_frame.pack(anchor='ne', padx=10, pady=5)
        self.lang_label = tk.Label(lang_frame, text=self.lang_strings[self.language]['lang'] + ":")
        self.lang_label.pack(side=tk.LEFT)
        self.lang_menu = ttk.Combobox(lang_frame, values=['UA', 'ENG'], width=5)
        self.lang_menu.set(self.language)
        self.lang_menu.bind("<<ComboboxSelected>>", self.switch_language)
        self.lang_menu.pack(side=tk.LEFT)

        self.notebook = ttk.Notebook(self.root)
        self.sim_tab = ttk.Frame(self.notebook)
        self.results_tab = ttk.Frame(self.notebook)
        # self.visuals_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.sim_tab, text=self.lang_strings[self.language]['title'])
        self.notebook.add(self.results_tab, text=self.lang_strings[self.language]['results'])
        # self.notebook.add(self.visuals_tab, text=self.lang_strings[self.language]['visuals'])
        self.notebook.pack(expand=1, fill='both')
        # --- Вкладка "Результати" з графіками у скролінгу ---
        self.analytics_text = ScrolledText(self.results_tab, height=2)
        self.analytics_text.pack(fill='both', expand=True, pady=10)
        # Створення основного контейнера
        self.graphs_frame = ttk.Frame(self.results_tab)
        self.graphs_frame.pack(fill='both', expand=True, pady=(10, 0))

        # Створення Canvas і Scrollbar
        canvas = tk.Canvas(self.graphs_frame)
        scrollbar = ttk.Scrollbar(self.graphs_frame, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)

        # Обгортка-контейнер, що буде прокручуватись
        scrollable_frame = ttk.Frame(canvas)
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        # Розміщення scrollable_frame всередині canvas
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")

        # Пакування canvas і скролбару
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # --- Перший графік – обробка партій ---
        self.figure1 = Figure(figsize=(9, 4), dpi=100)
        self.ax1 = self.figure1.add_subplot(111)
        self.canvas1 = FigureCanvasTkAgg(self.figure1, master=scrollable_frame)
        self.canvas1.get_tk_widget().pack(side='top', fill='x', expand=True, pady=15)


        self.model_label = tk.Label(self.sim_tab, text=self.lang_strings[self.language]['choose_model'])
        self.model_label.pack(pady=10)

        self.model_button = tk.Button(self.sim_tab, text="📁", command=self.choose_model)
        self.model_button.pack()

        self.model_path_label = tk.Label(self.sim_tab, text=f"{self.lang_strings[self.language]['selected']} - None")
        self.model_path_label.pack()

        self.param_label = tk.Label(self.sim_tab, text=self.lang_strings[self.language]['param'])
        self.param_label.pack(pady=(20, 5))

        self.selected_param = tk.StringVar()
        self.param_entry = ttk.Combobox(self.sim_tab, textvariable=self.selected_param, values=[''],
                                        width=30)
        self.param_entry.current(0)
        self.param_entry.pack()
        self.param_entry.bind("<<ComboboxSelected>>", lambda e: self.reset_variance_cache())

        self.output_label = tk.Label(self.sim_tab, text=self.lang_strings[self.language]['out_param'])
        self.output_label.pack(pady=(10, 5))

        self.selected_output = tk.StringVar()
        self.output_entry = ttk.Combobox(self.sim_tab, textvariable=self.selected_output, width=30)
        self.output_entry.pack()

        self.range_label = tk.Label(self.sim_tab, text=self.lang_strings[self.language]['range'])
        self.range_label.pack(pady=(20, 5))

        range_frame = tk.Frame(self.sim_tab)
        range_frame.pack()

        self.from_label = tk.Label(range_frame, text=self.lang_strings[self.language]['from'])
        self.from_label.grid(row=0, column=0)
        self.from_entry = tk.Entry(range_frame, width=10)
        self.from_entry.grid(row=0, column=1, padx=5)

        self.to_label = tk.Label(range_frame, text=self.lang_strings[self.language]['to'])
        self.to_label.grid(row=0, column=2)
        self.to_entry = tk.Entry(range_frame, width=10)
        self.to_entry.grid(row=0, column=3, padx=5)

        self.step_label = tk.Label(range_frame, text=self.lang_strings[self.language]['step'])
        self.step_label.grid(row=0, column=4)
        self.step_entry = tk.Entry(range_frame, width=10)
        self.step_entry.grid(row=0, column=5, padx=5)

        btn_frame = tk.Frame(self.sim_tab)
        btn_frame.pack(pady=(10, 5))

        self.calc_iter_button = tk.Button(
            btn_frame,
            text=self.lang_strings[self.language]['calc_iterations'],
            command=self.open_iterations_window
        )
        self.calc_iter_button.pack(side="left")

        info_label = tk.Label(
            btn_frame,
            text="ℹ",
            fg="blue",
            cursor="question_arrow",
            font=("Arial", 12)
        )
        info_label.pack(side="left", padx=5)

        ImageTooltip(info_label, "assets/formula_iterations.png")

        # --- Поле для кількості ітерацій ---
        iter_frame = tk.Frame(self.sim_tab)
        iter_frame.pack(pady=(10, 5))

        self.iter_label = tk.Label(iter_frame, text=self.lang_strings[self.language]['iterations'])
        self.iter_label.grid(row=0, column=0)

        self.iter_entry = tk.Entry(iter_frame, width=10)
        self.iter_entry.grid(row=0, column=1, padx=5)
        self.iter_entry.insert(0, " ")  # значення за замовчуванням


        button_frame = tk.Frame(self.sim_tab)
        button_frame.pack(pady=10)
        self.stop_button = tk.Button(
            button_frame,
            text=self.lang_strings[self.language]['stop'],
            command=self.stop_simulation,
            state='disabled'  #початково вимкнена
        )
        self.stop_button.grid(row=0, column=3, padx=5)
        self.start_button = tk.Button(button_frame, text=self.lang_strings[self.language]['start'],
                                      command=self.start_simulation)

        self.start_button.grid(row=0, column=0, padx=5)

        self.stop_button.grid(row=0, column=3, padx=5)

        self.export_button = tk.Button(button_frame, text=self.lang_strings[self.language]['export'],
                                       command=self.export_results)
        self.export_button.grid(row=0, column=1, padx=5)

        self.analytics_button = tk.Button(button_frame, text=self.lang_strings[self.language]['analytics'],
                                          command=self.show_analytics)
        self.analytics_button.grid(row=0, column=2, padx=5)

        self.result_label = tk.Label(self.sim_tab, text="", fg="blue")
        self.result_label.pack(pady=(5, 10))

        # ---- ПРОГРЕСБАР ----
        self.progress = ttk.Progressbar(
            self.sim_tab,
            orient="horizontal",
            length=400,
            mode="determinate"
        )
        self.progress.pack(pady=(5, 10))

        self.log_text = ScrolledText(self.sim_tab, height=10)
        self.log_text.pack(fill='both', expand=True, pady=10)
        self.log('interface_ready')

    def choose_model(self):
        path = filedialog.askopenfilename(filetypes=[("Simulink Models", "*.slx")])
        if path:
            self.model_path = path
            self.reset_variance_cache()

            self.model_path_label.config(
                text=f"{self.lang_strings[self.language]['selected']} - {path.split('/')[-1]}"
            )

            self.log(self.lang_strings[self.language]['model_selected'] + path)

            # лог про пошук
            self.log('searching_params')

            # запуск у окремому потоці
            threading.Thread(target=self.load_model_parameters, daemon=True).start()

    def load_model_parameters(self):
        try:
            eng = matlab.engine.start_matlab()

            model_name = self.model_path.split('/')[-1].replace('.slx', '')
            eng.load_system(self.model_path)

            const_blocks = eng.find_system(
                model_name,
                'BlockType', 'Constant',
                nargout=1
            )

            param_names = [block.split('/')[-1] for block in const_blocks]

            ws_blocks = eng.find_system(
                model_name,
                'BlockType', 'ToWorkspace',
                nargout=1
            )

            output_names = []
            for block in ws_blocks:
                var_name = eng.get_param(block, 'VariableName')
                output_names.append(var_name)

            self.root.after(
                0,
                self.update_param_and_outputs,
                param_names,
                output_names
            )

        except Exception as e:
            self.root.after(0, lambda: self.log(f"Error: {e}"))

    def update_param_and_outputs(self, params, outputs):
        self.param_entry["values"] = params
        if params:
            self.param_entry.current(0)

        self.output_entry["values"] = outputs

        if outputs:
            self.output_entry.current(0)

    def switch_language(self, event):
        self.language = self.lang_menu.get()

        self.root.title(self.lang_strings[self.language]['window_title'])
        self.notebook.tab(0, text=self.lang_strings[self.language]['title'])
        self.notebook.tab(1, text=self.lang_strings[self.language]['results'])

        self.lang_label.config(text=self.lang_strings[self.language]['lang'] + ":")

        self.model_label.config(text=self.lang_strings[self.language]['choose_model'])
        self.model_path_label.config(
            text=f"{self.lang_strings[self.language]['selected']} - {self.model_path or 'None'}")
        self.param_label.config(text=self.lang_strings[self.language]['param'])
        self.output_label.config(text=self.lang_strings[self.language]['out_param'])
        self.range_label.config(text=self.lang_strings[self.language]['range'])
        self.from_label.config(text=self.lang_strings[self.language]['from'])
        self.to_label.config(text=self.lang_strings[self.language]['to'])
        self.step_label.config(text=self.lang_strings[self.language]['step'])

        self.start_button.config(text=self.lang_strings[self.language]['start'])
        self.export_button.config(text=self.lang_strings[self.language]['export'])
        self.analytics_button.config(text=self.lang_strings[self.language]['analytics'])
        self.stop_button.config(text=self.lang_strings[self.language]['stop'])
        self.calc_iter_button.config(text=self.lang_strings[self.language]['calc_iterations'])
        self.iter_label.config(text=self.lang_strings[self.language]['iterations'])

        # --- Оновлення додаткового вікна (якщо воно відкрите) ---
        if hasattr(self, 'iter_win') and self.iter_win.winfo_exists():
            self.iter_win.title(self.lang_strings[self.language]['iter_window_title'])
            self.alpha_label.config(text=self.lang_strings[self.language]['confidence'])
            self.epsilon_label.config(text=self.lang_strings[self.language]['epsilon'])
            self.trials_label.config(text=self.lang_strings[self.language]['prob_iter'])
            self.calc_button.config(text=self.lang_strings[self.language]['win_calculate'])

        self.log('lang_switched')

    def threaded_simulation(self, model_path, param_name, output_name, start_val, end_val, step_val, num_iterations):
        def update_progress(percent):
            self.root.after(0, lambda: self.progress.config(value=percent))

        def on_complete():
            if df is None or df.empty:
                self.result_label.config(
                    text=" " + self.lang_strings[self.language].get('sim_empty', 'Simulation result is empty.'))
            else:
                self.result_label.config(text=self.lang_strings[self.language]['sim_done'])
                self.results_df = df
                self.param_name = param_name
                self.plot_graph(df)

            self.start_button.config(state='active')
            self.stop_button.config(state='disabled')

        try:
            df, param_name = run_simulation(
                model_path, param_name, output_name, start_val, end_val, step_val,
                num_iterations=num_iterations, log_callback=self.log,

                progress_callback=update_progress
            )
            self.root.after(0, on_complete)
        except Exception as e:
            self.root.after(0, lambda: [
                self.result_label.config(text=f"{self.lang_strings[self.language]['error_simulation']}: {e}"),
                self.start_button.config(state='active'),
                self.stop_button.config(state='disabled')
            ])

            self.progress["value"] = 0

    def log(self, key_or_text, **kwargs):
        if key_or_text in self.lang_strings[self.language]:
            message = self.lang_strings[self.language][key_or_text].format(**kwargs)
        else:
            message = key_or_text.format(**kwargs)

        full_message = f"[{datetime.now().strftime('%H:%M:%S')}] {message}"

        self.log_text.insert(tk.END, full_message + "\n")
        self.log_text.see(tk.END)
        self.log_text.update_idletasks()

    def clear_results(self):
        self.result_label.config(text="")
        self.log_text.delete(1.0, tk.END)
        self.analytics_text.delete(1.0, tk.END)

    def start_simulation(self):
        model_path = self.model_path
        param_name = self.selected_param.get()
        try:
            start_val = int(self.from_entry.get())
            end_val = int(self.to_entry.get())
            step_val = int(self.step_entry.get())
            num_iterations = int(self.iter_entry.get())
        except ValueError:
            messagebox.showerror(
                self.lang_strings[self.language]['error_title'],
                self.lang_strings[self.language]['error_range']
            )
            return

        self.clear_results()
        self.result_label.config(text=self.lang_strings[self.language]['sim_running'])

        self.progress["value"] = 0
        self.progress["maximum"] = 100

        self.simulation_running = True
        self.start_button.config(state='disabled')
        self.stop_button.config(state='active')

        output_name = self.selected_output.get()

        thread = threading.Thread(
            target=self.threaded_simulation,
            args=(model_path, param_name, output_name,
                  start_val, end_val, step_val, num_iterations)
        )
        thread.start()

    def open_iterations_window(self):
        self.iter_win = tk.Toplevel(self.root)
        self.iter_win.title(self.lang_strings[self.language]['iter_window_title'])
        self.iter_win.geometry("460x260")
        self.iter_win.grab_set()

        # --- alpha ---
        self.alpha_label = tk.Label(self.iter_win, text=self.lang_strings[self.language]['confidence'])
        self.alpha_label.pack(pady=(10, 0))
        self.alpha_var = tk.StringVar(value="0.95")
        self.alpha_combobox = ttk.Combobox(
            self.iter_win,
            textvariable=self.alpha_var,
            values=["0.95", "0.997"],
            state="readonly",
            width=10
        )
        self.alpha_combobox.pack()

        # --- epsilon ---
        self.epsilon_label = tk.Label(self.iter_win, text=self.lang_strings[self.language]['epsilon'])
        self.epsilon_label.pack(pady=(10, 0))
        self.epsilon_entry = tk.Entry(self.iter_win, width=10)
        self.epsilon_entry.insert(0, "0.05")
        self.epsilon_entry.pack()

        # --- пробні ітерації ---
        self.trials_label = tk.Label(self.iter_win, text=self.lang_strings[self.language]['prob_iter'])
        self.trials_label.pack(pady=(10, 0))
        self.trials_entry = tk.Entry(self.iter_win, width=10)
        self.trials_entry.insert(0, "40")
        self.trials_entry.pack()

        # --- кнопка ---
        self.calc_button = tk.Button(
            self.iter_win,
            text=self.lang_strings[self.language]['win_calculate'],
            command=lambda: self.calculate_required_iterations(
                self.iter_win,
                float(self.alpha_var.get()),
                self.epsilon_entry.get(),
                self.trials_entry.get()
            )
        )
        self.calc_button.pack(pady=15)

    def calculate_required_iterations(self, win, alpha, epsilon_str, trials_str):
        if not self.model_path:
            messagebox.showerror(
                self.lang_strings[self.language]['error_title'],
                self.lang_strings[self.language]['model_not_selected']
            )
            return

        try:
            epsilon = float(epsilon_str)
            trials = int(trials_str)
        except ValueError:
            messagebox.showerror(
                self.lang_strings[self.language]['error_title'],
                self.lang_strings[self.language]['invalid_params']
            )
            return

        try:
            start_val = int(self.from_entry.get())
            end_val = int(self.to_entry.get())
            step_val = int(self.step_entry.get())
        except ValueError:
            messagebox.showerror(
                self.lang_strings[self.language]['error_title'],
                self.lang_strings[self.language]['error_range']
            )
            return

        self.log('calc_iterations_start')

        def worker():
            try:
                if self.cached_variance is None or self.variance_iterations != trials:
                    sigma2 = estimate_variance(
                        self.model_path,
                        self.selected_param.get(),
                        self.selected_output.get(),
                        start_val,
                        end_val,
                        step_val,
                        trials,
                        progress_callback=self.update_progress
                    )

                    self.cached_variance = sigma2
                    self.variance_iterations = trials
                else:
                    sigma2 = self.cached_variance

                N = required_iterations(
                    epsilon,
                    alpha,
                    sigma2
                )

                def on_done():
                    self.log('calc_iterations_done', N=N)
                    self.iter_entry.delete(0, tk.END)
                    self.iter_entry.insert(0, str(N))
                    win.destroy()

                self.root.after(0, on_done)

            except Exception as e:
                self.root.after(0, lambda: self.log('iteration_error', err=e))

        threading.Thread(target=worker, daemon=True).start()

    def update_progress(self, percent):

        self.progress['value'] = percent
        self.root.update_idletasks()

    def stop_simulation(self):
        self.simulation_running = False
        self.stop_button.config(state='disabled')
        self.start_button.config(state='active')# одразу блокуємо, щоб не натискали двічі
        self.result_label.config(text=" " + self.lang_strings[self.language].get('sim_stopped', 'Simulation stopped'))
        self.log(self.lang_strings[self.language].get('sim_stopped', 'Simulation stopped'))

    def export_results(self):
        if self.results_df is None:
            self.log('no_results')
            return

        file_path = filedialog.asksaveasfilename(defaultextension=".xlsx", filetypes=[("Excel files", "*.xlsx")], title=self.lang_strings[self.language]['save_results'])
        if file_path:
            self.results_df.to_excel(file_path, index=False)
            self.log('export_done')

    def plot_graph(self, df):
        try:
            if df is None or not isinstance(df, pd.DataFrame) or df.empty:
                self.log('data_empty')
                return

            required_columns = ['param_value', 'result']
            for col in required_columns:
                if col not in df.columns:
                    self.log('missing_column', col=col)
                    return
                if df[col].isnull().any():
                    self.log('nan_column', col=col)
                    return

            # Очищаємо тільки перший графік
            self.ax1.clear()

            lang = self.lang_strings[self.language]

            self.ax1.plot(
                df['param_value'],
                df['result'],
                marker='o',
                linewidth=2
            )

            self.ax1.set_title(lang['graph_result_title'])
            self.ax1.set_xlabel(lang['graph1_xlabel'])
            self.ax1.set_ylabel(lang['graph1_ylabel'])
            self.ax1.grid(True)

            self.canvas1.draw()



            self.log('graph_is_built')

        except Exception as e:
            self.log('graph_build_error')
            self.log(str(e))

    def show_analytics(self):
        self.log('to_analytics')
        self.notebook.select(self.results_tab)

class ImageTooltip:
    def __init__(self, widget, image_path, max_width=600):
        self.widget = widget
        self.image_path = image_path
        self.max_width = max_width
        self.tip = None
        self.image = None

        widget.bind("<Enter>", self.show)
        widget.bind("<Leave>", self.hide)

    def show(self, event=None):
        if self.tip:
            return

        x = self.widget.winfo_rootx() + 20
        y = self.widget.winfo_rooty() + 20

        self.tip = tk.Toplevel(self.widget)
        self.tip.wm_overrideredirect(True)

        screen_width = self.widget.winfo_screenwidth()

        img = Image.open(self.image_path)

        if img.width > self.max_width:
            ratio = self.max_width / img.width
            new_size = (int(img.width * ratio), int(img.height * ratio))
            img = img.resize(new_size, Image.LANCZOS)

        self.image = ImageTk.PhotoImage(img)

        # Корекція позиції (щоб не вилізло за екран)
        if x + img.width > screen_width:
            x = screen_width - img.width - 10

        self.tip.wm_geometry(f"+{x}+{y}")

        label = tk.Label(self.tip, image=self.image, bg="white", relief="solid", borderwidth=1)
        label.pack()

    def hide(self, event=None):
        if self.tip:
            self.tip.destroy()
            self.tip = None


if __name__ == "__main__":
    root = ThemedTk(theme="clearlooks")
    root.geometry("1020x650")
    app = SimulationUI(root)
    root.mainloop()
