#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import re
import sys
import argparse
from datetime import datetime

def generate_svg(input_file, show_header):

    starts = {}      # {func: timestamp}
    ends = {}        # {func: timestamp}
    contexts = {}    # {func: context_string}
    
    first_time = 999999.0
    max_time = 0.0
    count = 0
    done = False

    # 正则匹配 calling/initcall 
    call_re = re.compile(r"\[\s*(\d+\.\d+)\]\s*(?:\[T\d+\])?\s*(.*?):\s+calling\s+([a-zA-Z0-9_.]+)\+")
    ret_re = re.compile(r"\[\s*(\d+\.\d+)\]\s*(?:\[T\d+\])?\s*(.*?):\s+initcall\s+([a-zA-Z0-9_.]+)\+.*returned")

    # 解析
    for line in input_file:
        if "Write protecting the" in line or "Freeing unused kernel memory" in line:
            done = True

        m = call_re.search(line)
        if m:
            ts, ctx, func = float(m.group(1)), m.group(2).strip(), m.group(3)
            if not done:
                starts[func] = ts
                contexts[func] = ctx
                if ts < first_time: first_time = ts
                count += 1
            continue

        m = ret_re.search(line)
        if m:
            ts, func = float(m.group(1)), m.group(3)
            if not done:
                ends[func] = ts
                if ts > max_time: max_time = ts

    if count == 0:
        print("Error: No initcall data found. Please check if the Log format is correct.", file=sys.stderr)
        sys.exit(1)

    # --- 绘图参数 ---
    FIXED_HEIGHT = 35.0     # 高度
    GAP = 4.0               # 垂直间距
    MIN_BLOCK_WIDTH = 300.0 # 最小宽度
    W_SCALE = 500.0         # 宽度放大系数
    
    sorted_contexts = sorted(list(set(contexts.values())))
    ctx_map = {ctx: i for i, ctx in enumerate(sorted_contexts)}
    col_spacing = 800.0     # 列间距
    
    sorted_funcs = sorted(starts.keys(), key=lambda x: starts[x])
    
    # 记录每列当前画到了哪个高度
    y_cursors = {ctx: 150.0 for ctx in sorted_contexts}

    # 3. 生成 SVG
    max_duration = 0
    for func in sorted_funcs:
        if func in ends:
            max_duration = max(max_duration, ends[func] - starts[func])
    
    svg_width = len(sorted_contexts) * col_spacing + (max_duration * W_SCALE) + 300
    
    ctx_counts = {ctx: 0 for ctx in sorted_contexts}
    for func in sorted_funcs:
        if func in ends:
            ctx_counts[contexts[func]] += 1
    
    max_y = max(ctx_counts.values()) * (FIXED_HEIGHT + GAP) + 250

    print('<?xml version="1.0" standalone="no"?>')
    print(f'<svg width="{svg_width}" height="{max_y}" version="1.1" xmlns="http://www.w3.org/2000/svg">')
    print('<rect width="100%" height="100%" fill="#ffffff"/>')

    if show_header:
        print(f'<text x="50" y="40" font-family="Verdana" font-size="20" font-weight="bold">Boot Analysis </text>')
        print(f'<text x="50" y="70" font-family="Verdana" font-size="14" fill="#666">Fixed Block Height: {FIXED_HEIGHT}px | Width Scale: {W_SCALE}px/s</text>')

    styles = ["#4D90FE", "#34A853", "#FBBC05", "#EA4335", "#8E44AD", "#2C3E50", "#16A085", "#27AE60"]

    # 绘制列标题 
    for ctx, i in ctx_map.items():
        print(f'<text x="{i*col_spacing + 50}" y="110" font-family="Verdana" font-size="20" font-weight="bold" fill="#333">{ctx}</text>')

    style_idx = 0
    for func in sorted_funcs:
        if func not in ends: continue
        
        ctx = contexts[func]
        dur = ends[func] - starts[func]
        
        x = ctx_map[ctx] * col_spacing + 50
        y = y_cursors[ctx]
        
        w = MIN_BLOCK_WIDTH + (dur * W_SCALE)
        style = styles[style_idx % len(styles)]
        style_idx += 1
        
        # 绘制矩形
        print(f'<rect x="{x}" width="{w:.2f}" y="{y}" height="{FIXED_HEIGHT}" rx="4" style="fill:{style};fill-opacity:0.7;stroke:#000;stroke-width:0.5"/>')
        
        # 绘制文字 
        cost_str = f"{(dur*1000000):.1f} us" if dur < 0.001 else f"{(dur*1000):.2f} ms"
        label = f"[{starts[func]:.4f}s] {func} ({cost_str})"
        print(f'<text x="{x + 8}" y="{y + 22}" font-family="Arial" font-size="12" font-weight="bold" fill="#000">{label}</text>')
        
        y_cursors[ctx] += (FIXED_HEIGHT + GAP)

    print('</svg>')

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='BootGraph')
    parser.add_argument('--header', action='store_true', help='Add kernel version and date')
    parser.add_argument('file', nargs='?', type=argparse.FileType('r', errors='ignore'), default=sys.stdin)
    args = parser.parse_args()

    generate_svg(args.file, args.header)
  
