"""Run the equation subset used by flu.dyn and plot the policy comparison."""

import ast
import csv
import os
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager


ROOT = Path(__file__).resolve().parent
SCENARIOS = (
    ("baseline", "无新增管控", 0.0, "#314d85", "-"),
    ("moderate", "中等管控", 0.35, "#be642a", "--"),
    ("strong", "较强管控", 0.65, "#0b7b77", "-."),
)
STOCKS = ("SUS", "EXPOSE", "L1", "REC")
OUTPUT_KEYS = ("SUS_K", "EXPOSE_K", "L1_K", "REC_K", "POL_K", "BETA_K", "R1_KL", "R2_KL", "R3_KL")
OUTPUT_HEADER = ("S", "L", "L1", "REC", "POL", "BETA", "R1", "R2", "R3")
ARITHMETIC = (ast.Expression, ast.BinOp, ast.UnaryOp, ast.Name, ast.Load,
              ast.Constant, ast.Add, ast.Sub, ast.Mult, ast.Div, ast.UAdd, ast.USub)


def read_model(path):
    specs = {}
    equations = {kind: [] for kind in "CNLAR"}
    for raw_line in path.read_text(encoding="ascii").splitlines():
        kind, _, body = raw_line.partition(" ")
        if kind in {"", "*", "NOTE", "PRINT", "PLOT", "RUN"}:
            continue
        if kind == "SPEC":
            for item in body.split("/"):
                name, value = item.split("=")
                specs[name] = float(value)
            continue
        target, value = map(str.strip, body.split("=", 1))
        value = re.sub(r"\b([A-Z][A-Z0-9]{0,5})\.(JK|KL|J|K)\b", r"\1_\2", value)
        formula = ast.parse(value, mode="eval")
        if any(not isinstance(node, ARITHMETIC) for node in ast.walk(formula)):
            raise ValueError(f"Unsupported expression in {raw_line}")
        equations[kind].append((target.replace(".", "_"), compile(formula, str(path), "eval")))
    return specs, equations


def run_model(specs, equations, gain, dt=None):
    dt = specs["DT"] if dt is None else dt
    constants = {"DT": dt}
    scope = {"__builtins__": {}}
    for name, formula in equations["C"]:
        constants[name] = eval(formula, scope, constants)
    constants["GAIN"] = gain
    prior = {name + "_J": eval(formula, scope, constants) for name, formula in equations["N"]}
    records = []
    for step in range(round(specs["LENGTH"] / dt) + 1):
        current = {**constants, **prior}
        if step == 0:
            current.update({name + "_K": prior[name + "_J"] for name in STOCKS})
        else:
            for name, formula in equations["L"]:
                current[name] = eval(formula, scope, current)
        for name, formula in equations["A"] + equations["R"]:
            current[name] = eval(formula, scope, current)
        records.append((step * dt, *(current[name] for name in OUTPUT_KEYS)))
        prior = {name + "_J": current[name + "_K"] for name in STOCKS}
        prior.update({name.replace("_KL", "_JK"): current[name] for name, _ in equations["R"]})
    return records


def write_results(results):
    with (ROOT / "仿真数据.csv").open("w", encoding="utf-8-sig", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(("scenario", "day", *OUTPUT_HEADER))
        for scenario, records in results.items():
            writer.writerows((scenario, *(f"{number:.8f}" for number in record)) for record in records)


def plot_results(results):
    font_path = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts" / "msyh.ttc"
    if font_path.is_file():
        font_manager.fontManager.addfont(font_path)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=font_path).get_name()
    else:
        plt.rcParams["font.family"] = ["Noto Sans CJK SC", "DejaVu Sans"]
    plt.rcParams.update({"font.size": 10, "axes.labelcolor": "#273748", "text.color": "#273748"})
    figure, panels = plt.subplots(2, 1, sharex=True, figsize=(8, 5.4), layout="constrained")
    for axis, variable, column in zip(panels, ("潜伏人数 L", "现患人数 L1"), (2, 3)):
        for scenario, label, _, color, linestyle in SCENARIOS:
            records = results[scenario]
            axis.plot([row[0] for row in records], [row[column] for row in records],
                      color=color, linestyle=linestyle, linewidth=2.15, label=label)
        axis.set_title(variable, loc="left", fontweight="bold", pad=7)
        axis.set_ylabel("人数（人）")
        axis.set_ylim(bottom=0)
        axis.set_xlim(0, 120)
        axis.set_xticks(range(0, 121, 20))
        axis.tick_params(length=3, color="#9baab6")
        axis.spines[["top", "right"]].set_visible(False)
        axis.spines[["bottom", "left"]].set_color("#9baab6")
        axis.grid(axis="y", color="#dce4e9", linewidth=0.75)
        axis.set_axisbelow(True)
    panels[0].legend(loc="upper right", ncol=1, frameon=False)
    panels[1].set_xlabel("仿真时间（天）")
    figure.savefig(ROOT / "政策情景对比.svg", metadata={"Date": None})
    plt.close(figure)


if __name__ == "__main__":
    specs, equations = read_model(ROOT / "flu.dyn")
    results = {scenario: run_model(specs, equations, gain) for scenario, _, gain, _, _ in SCENARIOS}
    write_results(results)
    plot_results(results)
