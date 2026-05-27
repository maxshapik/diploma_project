import numpy as np
import pandas as pd
import matlab.engine
import matplotlib.pyplot as plt

# Функція для отримання останнього значення з вектора Simulink
def extract_last(val):
    try:
        if isinstance(val, matlab.double):  # якщо значення з MATLAB
            flat = [float(v) for v in val._data]
            return flat[-1] if flat else 0.0
        elif isinstance(val, list):  # якщо список у Python
            return float(val[-1]) if val else 0.0
        else:  # просте число
            return float(val)
    except Exception as e:
        print(f"extract_last error: {e}")
        return 0.0

# Основна функція запуску серії симуляцій
def run_simulation(model_path, param_name, output_name, start_val, end_val, step_val, num_iterations, log_callback=None, progress_callback=None):
    # Запуск MATLAB і завантаження моделі
    eng = matlab.engine.start_matlab()  # Запуск MATLAB Engine
    model_name = model_path.split('/')[-1].replace('.slx', '')
    eng.load_system(model_path)

    # Формування списку значень параметра
    param_values = list(range(start_val, end_val + 1, step_val))
    total_steps = len(param_values) * num_iterations
    current_step = 0
    results = []

    for val in param_values:
        if log_callback:
            log_callback('starting_sim', param=param_name, val=val, iterations=num_iterations)
        else:
            print(f"→ {param_name}={val}, {num_iterations} ітерацій")

        param_results = []

        # Повторення симуляції num_iterations разів для кожного значення параметра
        for _ in range(num_iterations):
            try:
                # Зміна значення параметра безпосередньо у моделі
                eng.set_param(f"{model_name}/{param_name}", 'Value', str(val), nargout=0)
                #random_value = np.random.randint(1, 50)
                #eng.set_param(f"{model_name}/qSim_const", 'Value', str(random_value), nargout=0)
                eng.sim(model_name, nargout=1)

                # Отримання результатів із MATLAB Workspace
                try:
                    result = extract_last(eng.workspace[output_name])
                except:
                    result = 0.0

                # Додавання результатів
                param_results.append(result)

                current_step += 1
                if progress_callback:
                    percent = int(current_step / total_steps * 100)
                    progress_callback(percent)

            except Exception as e:
                error_msg = f"Simulation error: {e}"
                if log_callback:
                    log_callback(error_msg)
                else:
                    print(error_msg)

                param_results.append(0.0)

        # Усереднення результатів по num_iterations симуляціях
        mean_result = np.mean(param_results)

        if log_callback:
            log_callback('simulation_done', param=param_name, val=val, mean_result=mean_result)
        else:
            print(f"{param_name}={val} → середній result = {mean_result:.4f}")

        # Збереження рядка результату
        results.append((val, mean_result))

    eng.quit()

    # Формування фінальної таблиці результатів
    df = pd.DataFrame(results, columns=[
        'param_value',
        'result'
    ])
    return df, param_name

def estimate_variance(model_path, param_name, output_name, start_val, end_val, step_val, num_iterations, progress_callback=None):
    eng = matlab.engine.start_matlab()
    model_name = model_path.split('/')[-1].replace('.slx', '')
    eng.load_system(model_path)

    param_values = list(range(start_val, end_val + 1, step_val))
    val_ref = param_values[len(param_values) // 2]

    param_results = []

    for i in range(num_iterations):
        # Зміна значення параметра безпосередньо у моделі
        eng.set_param(f"{model_name}/{param_name}", 'Value', str(val_ref), nargout=0)
        #random_value = np.random.randint(1, 50)
        #eng.set_param(f"{model_name}/qSim_const", 'Value', str(random_value), nargout=0)
        eng.sim(model_name, nargout=1)

        # Отримання результатів із MATLAB Workspace
        try:
            result = extract_last(
                eng.workspace[output_name]
            )
        except:
            result = 0.0

        param_results.append(result)

        if progress_callback:
            percent = int((i + 1) / num_iterations * 100)
            progress_callback(percent)

    eng.quit()

    print("param_results =", param_results)

    sigma2 = np.var(param_results, ddof=1)

    return sigma2

def required_iterations(epsilon, alpha, sigma2):
    if alpha == 0.95:
        t_alpha = 1.96
    elif alpha == 0.997:
        t_alpha = 3.0
    else:
        raise ValueError("Unsupported alpha")


    N = (t_alpha** 2 * sigma2) / (epsilon** 2) + 1

    return int(np.ceil(N))

if __name__ == "__main__":
    model_path = "Prod_2023a0x2840x29.slx"
    param_name = "buffer_size"

    start_val = 1
    end_val = 5
    step_val = 1

    df, param = run_simulation(model_path, param_name, start_val, end_val, step_val)

    print("\nРезультати симуляцій:")
    print(df)

    plt.figure(figsize=(8, 5))
    plt.plot(df['param_value'], df['processed_ratio'], marker='o')
    plt.xlabel(param)
    plt.ylabel('Processed Ratio')
    plt.title('Залежність ефективності від параметра')
    plt.grid(True)
    plt.show()