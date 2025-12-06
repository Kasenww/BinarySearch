import time, random
from typing import List, Dict, Any, Optional, Tuple
import gradio as gr
import plotly.graph_objects as go

def create_random_array(n, min, max):
    rng = random.Random()
    arr = [rng.randint(min, max) for _ in range(n)]
    arr.sort()
    return arr

def binary_search_events(arr, target):
    lower, higher, iter = 0, len(arr) - 1, 0
    while lower <= higher:
        iter += 1
        yield {"type":"range","L":lower,"H":higher,"iter":iter}
        mid = lower + (higher-lower)//2
        yield {"type":"mid","M":mid}
        if arr[mid] == target:
            yield {"type":"found","M":mid}
            return
        elif arr[mid] < target:
            lower = mid + 1
            yield {"type":"left","L":lower}
        else:
            higher = mid - 1
            yield {"type":"right","H":higher}
    yield {"type":"nf"}

def base_figure(arr, target):
    n = len(arr)
    colors = ["#d0d0d0"]*n
    fig = go.Figure(
        data=[go.Bar(x=list(range(n)), y=arr, marker_color=colors, marker_line_color="#444", marker_line_width=1)],
        layout=go.Layout(
            height=300, margin=dict(l=30,r=10,t=40,b=40),
            xaxis=dict(title="Index", dtick=1),
            yaxis=dict(title="Value", gridcolor="rgba(0,0,0,0.1)"),
            title=f"Binary Search — Target={target}"
        )
    )
    return fig

def color_update(colors, L, H, M, found,eliminated):
    n = len(colors)
    # default gray
    new = ["#eeeeee"]*n  # eliminated base
    for i in range(n):
        new[i] = "#eeeeee"
    # active range
    if 0 <= L <= H < n:
        for i in range(L, H+1):
            new[i] = "#87b5ff"
    # mid
    if M is not None and 0 <= M < n:
        new[M] = "#ffa94d"
    # found
    if found is not None:
        new[found] = "#69db7c"
    return new

def init(n, vmax, target, manual):
    if manual.strip():
        arr = [int(x) for x in manual.replace(",", " ").split()]
        if arr != sorted(arr):
            raise gr.Error("Array must be sorted.")
    else:
        arr = create_random_array(int(n), 0, int(vmax))
    fig = base_figure(arr, int(target))
    state = {
        "arr": arr, "target": int(target),
        "L": 0, "H": len(arr)-1, "M": None, "iter": 0,
        "gen": list(binary_search_events(arr, int(target))),
        "idx": 0, "found": None, "done": False
    }

    colors = color_update(["#d0d0d0"]*len(arr), 0, len(arr)-1, None, None, None)
    fig.update_traces(marker_color=colors)
    return fig, state

def apply_step(state: Dict[str,Any]):
    if state is None or state.get("done"):
        return state
    if state["idx"] >= len(state["gen"]):
        state["done"] = True
        return state

    ev = state["gen"][state["idx"]]; state["idx"] += 1
    t = ev["type"]
    if t == "range":
        state["L"], state["H"], state["iter"] = ev["L"], ev["H"], ev["iter"]
    elif t == "mid":
        state["M"] = ev["M"]
    elif t == "left":
        state["L"] = ev["L"]; state["M"] = None
    elif t == "right":
        state["H"] = ev["H"]; state["M"] = None
    elif t == "found":
        state["found"] = ev["M"]; state["done"] = True
    elif t == "nf":
        state["done"] = True
    return state

def render(state: Dict[str,Any]):
    arr = state["arr"]; n = len(arr)
    fig = base_figure(arr, state["target"])
    colors = color_update(["#d0d0d0"]*n, max(0,state["L"]), max(-1,state["H"]), state["M"], state["found"], None)
    fig.update_traces(marker_color=colors)
    suffix = " — FOUND" if state["found"] is not None else (" — Not Found" if state["done"] else "")
    fig.update_layout(title=f"Binary Search — Target={state['target']} | L={state['L']} H={state['H']} M={state['M']} | Iter={state['iter']}{suffix}")
    return fig

def step(state):
    state = apply_step(state)
    return render(state), state

def play(state, delay_ms):
    # run until stop condition or safety cap
    if state is None: 
        raise gr.Error("Please click Generate/Update first.")
    cap = 200
    while not state.get("done") and cap>0:
        _, state = apply_step(state)
        cap -= 1
        time.sleep(max(0, int(delay_ms))/1000.0)
    return render(state), state

def reset(state):
    if state is None or "arr" not in state:
        raise gr.Error("Nothing to reset. Please click Generate/Update first.")
    arr, t = state["arr"], state["target"]
    n = len(arr)
    vmax = max(arr) if arr else 0
    manual = ""
    fig, new_state = init(n, vmax, t, manual)
    return fig, new_state

with gr.Blocks(title="Binary Search") as demo:
    gr.Markdown("### Binary Search Visualizer")
    with gr.Row():
        with gr.Column(scale=1):
            n = gr.Slider(5, 100, value=30, step=1, label="Array size")
            vmax = gr.Slider(10, 999, value=100, step=1, label="Value range max (min=0)")
            target = gr.Number(value=25, label="Target")
            manual = gr.Textbox(label="Manually input array (has to be sorted)", placeholder="e.g. 1 2 3 5 8")
            gen_button = gr.Button("Generate/Update")
            step_button = gr.Button("Step ▶")
            play_button = gr.Button("Play ▷")
            reset_button = gr.Button("Reset ⟲")
            state = gr.State()
        with gr.Column(scale=2):
            fig = gr.Plot(label="Visualization")
    gen_button.click(init, [n, vmax, target, manual], [fig, state])
    step_button.click(step, [state], [fig, state])
    play_button.click(play, [state, gr.Number(80, visible=False)], [fig, state])  # ~12 fps
    reset_button.click(reset, [state], [fig, state])

if __name__ == "__main__":
    demo.launch()