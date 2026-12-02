"""
Plotly を使った可視化モジュール。
"""

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots


def plot_temperature(result_df: pd.DataFrame, city_name: str = "") -> go.Figure:
    """室温と外気温の時系列グラフ"""
    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=result_df.index,
        y=result_df["T_room"],
        name="室温",
        line=dict(color="#e74c3c", width=2),
        hovertemplate="%{x|%m/%d %H:%M}<br>室温: %{y:.1f}°C<extra></extra>",
    ))

    fig.add_trace(go.Scatter(
        x=result_df.index,
        y=result_df["T_outdoor"],
        name="外気温",
        line=dict(color="#3498db", width=1.5, dash="dot"),
        hovertemplate="%{x|%m/%d %H:%M}<br>外気温: %{y:.1f}°C<extra></extra>",
    ))

    # 快適温度帯の帯グラフ
    fig.add_hrect(
        y0=18, y1=26,
        fillcolor="rgba(46, 204, 113, 0.1)",
        line_width=0,
        annotation_text="快適帯 (18-26°C)",
        annotation_position="top left",
        annotation_font_size=11,
        annotation_font_color="rgba(46, 204, 113, 0.8)",
    )

    title = f"室温シミュレーション結果"
    if city_name:
        title += f" — {city_name}"

    fig.update_layout(
        title=dict(text=title, font=dict(size=16)),
        xaxis=dict(title="日時", tickformat="%m/%d", dtick=86400000),
        yaxis=dict(title="温度 (°C)"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        hovermode="x unified",
        height=420,
        margin=dict(l=60, r=20, t=60, b=60),
        plot_bgcolor="#fafafa",
        paper_bgcolor="white",
    )
    fig.update_xaxes(showgrid=True, gridcolor="#eeeeee")
    fig.update_yaxes(showgrid=True, gridcolor="#eeeeee")
    return fig


# ── 室モデル可視化 ──────────────────────────────────────────────

def plot_room_3d(room) -> go.Figure:
    """室モデルの 3D ボックス図。壁・屋根・床・窓を色分けして表示する。"""
    L, W, H = room.length, room.width, room.height
    fig = go.Figure()

    def _box(x0,x1,y0,y1,z0,z1,color,opacity,name,show_leg=False):
        x=[x0,x1,x1,x0,x0,x1,x1,x0]; y=[y0,y0,y1,y1,y0,y0,y1,y1]; z=[z0,z0,z0,z0,z1,z1,z1,z1]
        fig.add_trace(go.Mesh3d(x=x,y=y,z=z,i=[0,0,0,4,4,4],j=[1,2,3,5,6,7],k=[2,3,1,6,7,5],
            color=color,opacity=opacity,name=name,showlegend=show_leg,flatshading=True,hoverinfo="name"))

    _box(0,L,0,W,0,0.02,"#c8a96e",0.95,"床",True)
    _box(0,L,0,W,H-0.02,H,"#8B5E3C",0.85,"屋根",True)
    _box(0,L,W-0.05,W,0,H,"#aac4e0",0.55,"北壁",True)
    _box(0,0.05,0,W,0,H,"#aac4e0",0.55,"壁",False)

    wh=H*0.6; wz=H*0.2
    sw=room.window_ratio_south; wsw=L*sw; ms=(L-wsw)/2
    for x0,x1,z0,z1 in [(0,ms,0,H),(ms+wsw,L,0,H),(ms,ms+wsw,0,wz),(ms,ms+wsw,wz+wh,H)]:
        _box(x0,x1,-0.05,0,z0,z1,"#aac4e0",0.55,"南壁",False)
    _box(ms,ms+wsw,-0.04,0.01,wz,wz+wh,"#87ceeb",0.4,f"南窓 SHGC={room.shgc:.2f}",True)

    ew=room.window_ratio_east; wew=W*ew; me=(W-wew)/2
    for y0,y1,z0,z1 in [(0,me,0,H),(me+wew,W,0,H),(me,me+wew,0,wz),(me,me+wew,wz+wh,H)]:
        _box(L-0.05,L,y0,y1,z0,z1,"#aac4e0",0.55,"東壁",False)
    _box(L-0.04,L+0.01,me,me+wew,wz,wz+wh,"#87ceeb",0.4,"東窓",False)

    fig.add_trace(go.Scatter3d(x=[L/2],y=[-0.9],z=[H*0.5],mode="text",text=["南↑"],
        textfont=dict(size=14,color="#e74c3c"),showlegend=False,hoverinfo="skip"))
    fig.add_trace(go.Scatter3d(x=[L/2],y=[W+0.7],z=[H*0.5],mode="text",text=["北"],
        textfont=dict(size=14,color="#3498db"),showlegend=False,hoverinfo="skip"))
    for pts,lbl in [([(0,-0.7,0),(L,-0.7,0)],f"奥行{L}m"),([(L+0.7,0,0),(L+0.7,W,0)],f"間口{W}m"),
                    ([(0,0,0),(0,0,H)],f"CH{H}m")]:
        fig.add_trace(go.Scatter3d(x=[p[0] for p in pts],y=[p[1] for p in pts],z=[p[2] for p in pts],
            mode="lines+text",line=dict(color="#555",width=3,dash="dot"),
            text=["",lbl],textfont=dict(size=11,color="#333"),showlegend=False,hoverinfo="skip"))

    fig.update_layout(
        title=dict(text=f"室モデル 3D ビュー  ({L}m × {W}m × {H}m)",font=dict(size=15)),
        scene=dict(xaxis=dict(title="奥行(m)",showbackground=False),
                   yaxis=dict(title="間口(m)",showbackground=False),
                   zaxis=dict(title="高さ(m)",showbackground=False),
                   aspectmode="data",camera=dict(eye=dict(x=1.9,y=-1.9,z=1.1)),bgcolor="#f8f9fa"),
        legend=dict(x=1.0,y=0.95,bgcolor="rgba(255,255,255,0.85)",bordercolor="#ddd",borderwidth=1,font=dict(size=11)),
        height=500,margin=dict(l=0,r=0,t=50,b=0),paper_bgcolor="white")
    return fig


def plot_floor_plan(room) -> go.Figure:
    """平面図: 窓位置・方位を表示"""
    L, W = room.length, room.width
    t = 0.18
    fig = go.Figure()
    fig.add_shape(type="rect",x0=0,x1=L,y0=0,y1=W,fillcolor="#f5f0e8",line=dict(color="#888",width=2))
    for x0,x1,y0,y1 in [(0,L,-t,0),(0,L,W,W+t),(-t,0,-t,W+t),(L,L+t,-t,W+t)]:
        fig.add_shape(type="rect",x0=x0,x1=x1,y0=y0,y1=y1,fillcolor="#b0b8c1",line=dict(color="#888",width=1))

    def _win(x0,x1,y0,y1,lbl):
        fig.add_shape(type="rect",x0=x0,x1=x1,y0=y0,y1=y1,fillcolor="#87ceeb",line=dict(color="#2980b9",width=2))
        fig.add_annotation(x=(x0+x1)/2,y=(y0+y1)/2,text=lbl,showarrow=False,font=dict(size=9,color="#1a5276"),align="center")

    sw=room.window_ratio_south*L; mx=(L-sw)/2
    _win(mx,mx+sw,-t,0,f"南窓<br>{sw:.1f}m")
    nw=room.window_ratio_north*L; mx=(L-nw)/2
    _win(mx,mx+nw,W,W+t,f"北窓<br>{nw:.1f}m")
    ew=room.window_ratio_east*W; my=(W-ew)/2
    _win(L,L+t,my,my+ew,f"東<br>{ew:.1f}m")
    ww=room.window_ratio_west*W; my=(W-ww)/2
    _win(-t,0,my,my+ww,f"西<br>{ww:.1f}m")

    fig.add_annotation(x=L/2,y=W+0.85,text="N ↑",showarrow=False,font=dict(size=18,color="#2c3e50",family="Arial Black"))
    fig.add_annotation(x=L/2,y=-0.55,text=f"← {L} m →",showarrow=False,font=dict(size=12,color="#555"))
    fig.add_annotation(x=L+0.65,y=W/2,text=f"↕ {W} m",showarrow=False,font=dict(size=12,color="#555"),textangle=-90)
    fig.update_layout(title=dict(text="平面図",font=dict(size=14)),
        xaxis=dict(range=[-0.9,L+1.0],showgrid=False,zeroline=False,showticklabels=False,scaleanchor="y"),
        yaxis=dict(range=[-0.85,W+1.3],showgrid=False,zeroline=False,showticklabels=False),
        height=340,margin=dict(l=10,r=10,t=40,b=10),plot_bgcolor="white",paper_bgcolor="white")
    return fig


def plot_u_value_comparison(room) -> go.Figure:
    """U 値の棒グラフと省エネ基準比較"""
    parts=["壁","屋根","床","窓"]
    vals=[room.u_wall,room.u_roof,room.u_floor,room.u_window]
    ref_h28=[2.0,1.0,2.0,3.5]; ref_zeh=[1.0,0.5,1.0,2.33]; ref_g2=[0.5,0.24,0.5,1.2]
    fig=go.Figure()
    fig.add_trace(go.Bar(name="設定値",x=parts,y=vals,
        marker_color=["#2ecc71" if v<=r else "#e74c3c" for v,r in zip(vals,ref_h28)],
        text=[f"{v}" for v in vals],textposition="outside",width=0.4))
    for ref,name,color,dash in [(ref_h28,"H28省エネ基準","#e67e22","dot"),(ref_zeh,"ZEH水準","#3498db","dash"),(ref_g2,"HEAT20 G2","#9b59b6","longdash")]:
        fig.add_trace(go.Scatter(name=name,x=parts,y=ref,mode="markers+lines",
            line=dict(color=color,dash=dash,width=2),marker=dict(size=9)))
    fig.update_layout(title=dict(text="U 値比較 (設定値 vs 省エネ基準)",font=dict(size=14)),
        yaxis=dict(title="熱貫流率 (W/m²K)",rangemode="tozero"),
        legend=dict(orientation="h",yanchor="bottom",y=1.02,xanchor="right",x=1),
        height=340,margin=dict(l=50,r=10,t=60,b=40),plot_bgcolor="#fafafa",paper_bgcolor="white",bargap=0.35)
    fig.update_yaxes(showgrid=True,gridcolor="#eeeeee")
    return fig


def plot_window_area_breakdown(room) -> go.Figure:
    """部位面積の内訳ドーナツグラフ"""
    areas=room.wall_areas()
    labels=["南窓","北窓","東窓","西窓","南壁","北壁","東壁","西壁","屋根","床"]
    values=[areas["south_win"],areas["north_win"],areas["east_win"],areas["west_win"],
            areas["south_wall"],areas["north_wall"],areas["east_wall"],areas["west_wall"],areas["roof"],areas["floor"]]
    colors=(["#87ceeb","#a8d8ea","#74b9ff","#b2bec3"]+["#b0bec5","#90a4ae","#78909c","#546e7a"]+["#a1887f","#c8a96e"])
    fig=go.Figure(go.Pie(labels=labels,values=values,hole=0.45,sort=False,
        marker=dict(colors=colors,line=dict(color="white",width=1.5)),
        hovertemplate="%{label}: %{value:.2f} m²<br>(%{percent})<extra></extra>",
        textinfo="label+percent",textfont=dict(size=10)))
    fig.update_layout(title=dict(text="部位面積の内訳",font=dict(size=14)),
        height=340,margin=dict(l=10,r=10,t=50,b=10),paper_bgcolor="white",showlegend=False)
    return fig


def plot_heat_balance(result_df: pd.DataFrame) -> go.Figure:
    """熱収支の積み上げグラフ"""
    # 日集計
    daily = result_df[["Q_solar", "Q_cond", "Q_infil", "Q_internal", "Q_hvac"]].resample("D").mean()

    fig = go.Figure()

    colors = {
        "Q_solar": "#f39c12",
        "Q_cond": "#3498db",
        "Q_infil": "#9b59b6",
        "Q_internal": "#e74c3c",
        "Q_hvac": "#1abc9c",
    }
    labels = {
        "Q_solar": "日射取得",
        "Q_cond": "貫流熱",
        "Q_infil": "換気・隙間風",
        "Q_internal": "内部発熱",
        "Q_hvac": "空調",
    }

    for col in ["Q_solar", "Q_cond", "Q_infil", "Q_internal", "Q_hvac"]:
        fig.add_trace(go.Bar(
            x=daily.index,
            y=daily[col],
            name=labels[col],
            marker_color=colors[col],
            hovertemplate=f"{labels[col]}: %{{y:.0f}} W<extra></extra>",
        ))

    fig.update_layout(
        title=dict(text="日平均熱収支", font=dict(size=16)),
        xaxis=dict(title="日付", tickformat="%m/%d"),
        yaxis=dict(title="熱量 (W)"),
        barmode="relative",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        height=380,
        margin=dict(l=60, r=20, t=60, b=60),
        plot_bgcolor="#fafafa",
        paper_bgcolor="white",
    )
    fig.update_xaxes(showgrid=True, gridcolor="#eeeeee")
    fig.update_yaxes(showgrid=True, gridcolor="#eeeeee", zeroline=True, zerolinecolor="#555")
    return fig


def plot_temperature_heatmap(result_df: pd.DataFrame) -> go.Figure:
    """時刻 × 日付の室温ヒートマップ"""
    df = result_df[["T_room"]].copy()
    df["date"] = df.index.date
    df["hour"] = df.index.hour

    pivot = df.pivot_table(index="hour", columns="date", values="T_room", aggfunc="mean")

    fig = go.Figure(data=go.Heatmap(
        z=pivot.values,
        x=[str(c) for c in pivot.columns],
        y=pivot.index,
        colorscale="RdBu_r",
        colorbar=dict(title="室温 (°C)"),
        hovertemplate="日付: %{x}<br>時刻: %{y}時<br>室温: %{z:.1f}°C<extra></extra>",
    ))

    fig.update_layout(
        title=dict(text="室温ヒートマップ (時刻 × 日付)", font=dict(size=16)),
        xaxis=dict(title="日付", nticks=10),
        yaxis=dict(title="時刻 (時)", autorange="reversed"),
        height=380,
        margin=dict(l=70, r=20, t=60, b=60),
    )
    return fig


def plot_daily_stats(result_df: pd.DataFrame) -> go.Figure:
    """日別の最高・最低・平均室温"""
    daily_max = result_df["T_room"].resample("D").max()
    daily_min = result_df["T_room"].resample("D").min()
    daily_mean = result_df["T_room"].resample("D").mean()
    outdoor_mean = result_df["T_outdoor"].resample("D").mean()

    fig = go.Figure()

    # 最高〜最低の帯
    fig.add_trace(go.Scatter(
        x=list(daily_max.index) + list(daily_min.index[::-1]),
        y=list(daily_max.values) + list(daily_min.values[::-1]),
        fill="toself",
        fillcolor="rgba(231, 76, 60, 0.15)",
        line=dict(color="rgba(255,255,255,0)"),
        name="室温範囲 (最高〜最低)",
        hoverinfo="skip",
    ))

    fig.add_trace(go.Scatter(
        x=daily_mean.index,
        y=daily_mean.values,
        name="日平均室温",
        line=dict(color="#e74c3c", width=2),
    ))

    fig.add_trace(go.Scatter(
        x=outdoor_mean.index,
        y=outdoor_mean.values,
        name="日平均外気温",
        line=dict(color="#3498db", width=1.5, dash="dot"),
    ))

    fig.update_layout(
        title=dict(text="日別室温統計", font=dict(size=16)),
        xaxis=dict(title="日付", tickformat="%m/%d"),
        yaxis=dict(title="温度 (°C)"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        height=380,
        margin=dict(l=60, r=20, t=60, b=60),
        plot_bgcolor="#fafafa",
        paper_bgcolor="white",
    )
    fig.update_xaxes(showgrid=True, gridcolor="#eeeeee")
    fig.update_yaxes(showgrid=True, gridcolor="#eeeeee")
    return fig


# ── 室モデル可視化 ──────────────────────────────────────────────

def plot_room_3d(room) -> go.Figure:
    """室モデルの 3D ボックス図。壁・屋根・床・窓を色分けして表示する。"""
    L, W, H = room.length, room.width, room.height
    fig = go.Figure()

    def _box(x0,x1,y0,y1,z0,z1,color,opacity,name,show_leg=False):
        x=[x0,x1,x1,x0,x0,x1,x1,x0]; y=[y0,y0,y1,y1,y0,y0,y1,y1]; z=[z0,z0,z0,z0,z1,z1,z1,z1]
        fig.add_trace(go.Mesh3d(x=x,y=y,z=z,i=[0,0,0,4,4,4],j=[1,2,3,5,6,7],k=[2,3,1,6,7,5],
            color=color,opacity=opacity,name=name,showlegend=show_leg,flatshading=True,hoverinfo="name"))

    _box(0,L,0,W,0,0.02,"#c8a96e",0.95,"床",True)
    _box(0,L,0,W,H-0.02,H,"#8B5E3C",0.85,"屋根",True)
    _box(0,L,W-0.05,W,0,H,"#aac4e0",0.55,"北壁",True)
    _box(0,0.05,0,W,0,H,"#aac4e0",0.55,"壁",False)

    wh=H*0.6; wz=H*0.2
    sw=room.window_ratio_south; wsw=L*sw; ms=(L-wsw)/2
    for x0,x1,z0,z1 in [(0,ms,0,H),(ms+wsw,L,0,H),(ms,ms+wsw,0,wz),(ms,ms+wsw,wz+wh,H)]:
        _box(x0,x1,-0.05,0,z0,z1,"#aac4e0",0.55,"南壁",False)
    _box(ms,ms+wsw,-0.04,0.01,wz,wz+wh,"#87ceeb",0.4,f"南窓 SHGC={room.shgc:.2f}",True)

    ew=room.window_ratio_east; wew=W*ew; me=(W-wew)/2
    for y0,y1,z0,z1 in [(0,me,0,H),(me+wew,W,0,H),(me,me+wew,0,wz),(me,me+wew,wz+wh,H)]:
        _box(L-0.05,L,y0,y1,z0,z1,"#aac4e0",0.55,"東壁",False)
    _box(L-0.04,L+0.01,me,me+wew,wz,wz+wh,"#87ceeb",0.4,"東窓",False)

    fig.add_trace(go.Scatter3d(x=[L/2],y=[-0.9],z=[H*0.5],mode="text",text=["南↑"],
        textfont=dict(size=14,color="#e74c3c"),showlegend=False,hoverinfo="skip"))
    fig.add_trace(go.Scatter3d(x=[L/2],y=[W+0.7],z=[H*0.5],mode="text",text=["北"],
        textfont=dict(size=14,color="#3498db"),showlegend=False,hoverinfo="skip"))
    for pts,lbl in [([(0,-0.7,0),(L,-0.7,0)],f"奥行{L}m"),([(L+0.7,0,0),(L+0.7,W,0)],f"間口{W}m"),
                    ([(0,0,0),(0,0,H)],f"CH{H}m")]:
        fig.add_trace(go.Scatter3d(x=[p[0] for p in pts],y=[p[1] for p in pts],z=[p[2] for p in pts],
            mode="lines+text",line=dict(color="#555",width=3,dash="dot"),
            text=["",lbl],textfont=dict(size=11,color="#333"),showlegend=False,hoverinfo="skip"))

    fig.update_layout(
        title=dict(text=f"室モデル 3D ビュー  ({L}m × {W}m × {H}m)",font=dict(size=15)),
        scene=dict(xaxis=dict(title="奥行(m)",showbackground=False),
                   yaxis=dict(title="間口(m)",showbackground=False),
                   zaxis=dict(title="高さ(m)",showbackground=False),
                   aspectmode="data",camera=dict(eye=dict(x=1.9,y=-1.9,z=1.1)),bgcolor="#f8f9fa"),
        legend=dict(x=1.0,y=0.95,bgcolor="rgba(255,255,255,0.85)",bordercolor="#ddd",borderwidth=1,font=dict(size=11)),
        height=500,margin=dict(l=0,r=0,t=50,b=0),paper_bgcolor="white")
    return fig


def plot_floor_plan(room) -> go.Figure:
    """平面図: 窓位置・方位を表示"""
    L, W = room.length, room.width
    t = 0.18
    fig = go.Figure()
    fig.add_shape(type="rect",x0=0,x1=L,y0=0,y1=W,fillcolor="#f5f0e8",line=dict(color="#888",width=2))
    for x0,x1,y0,y1 in [(0,L,-t,0),(0,L,W,W+t),(-t,0,-t,W+t),(L,L+t,-t,W+t)]:
        fig.add_shape(type="rect",x0=x0,x1=x1,y0=y0,y1=y1,fillcolor="#b0b8c1",line=dict(color="#888",width=1))

    def _win(x0,x1,y0,y1,lbl):
        fig.add_shape(type="rect",x0=x0,x1=x1,y0=y0,y1=y1,fillcolor="#87ceeb",line=dict(color="#2980b9",width=2))
        fig.add_annotation(x=(x0+x1)/2,y=(y0+y1)/2,text=lbl,showarrow=False,font=dict(size=9,color="#1a5276"),align="center")

    sw=room.window_ratio_south*L; mx=(L-sw)/2
    _win(mx,mx+sw,-t,0,f"南窓<br>{sw:.1f}m")
    nw=room.window_ratio_north*L; mx=(L-nw)/2
    _win(mx,mx+nw,W,W+t,f"北窓<br>{nw:.1f}m")
    ew=room.window_ratio_east*W; my=(W-ew)/2
    _win(L,L+t,my,my+ew,f"東<br>{ew:.1f}m")
    ww=room.window_ratio_west*W; my=(W-ww)/2
    _win(-t,0,my,my+ww,f"西<br>{ww:.1f}m")

    fig.add_annotation(x=L/2,y=W+0.85,text="N ↑",showarrow=False,font=dict(size=18,color="#2c3e50",family="Arial Black"))
    fig.add_annotation(x=L/2,y=-0.55,text=f"← {L} m →",showarrow=False,font=dict(size=12,color="#555"))
    fig.add_annotation(x=L+0.65,y=W/2,text=f"↕ {W} m",showarrow=False,font=dict(size=12,color="#555"),textangle=-90)
    fig.update_layout(title=dict(text="平面図",font=dict(size=14)),
        xaxis=dict(range=[-0.9,L+1.0],showgrid=False,zeroline=False,showticklabels=False,scaleanchor="y"),
        yaxis=dict(range=[-0.85,W+1.3],showgrid=False,zeroline=False,showticklabels=False),
        height=340,margin=dict(l=10,r=10,t=40,b=10),plot_bgcolor="white",paper_bgcolor="white")
    return fig


def plot_u_value_comparison(room) -> go.Figure:
    """U 値の棒グラフと省エネ基準比較"""
    parts=["壁","屋根","床","窓"]
    vals=[room.u_wall,room.u_roof,room.u_floor,room.u_window]
    ref_h28=[2.0,1.0,2.0,3.5]; ref_zeh=[1.0,0.5,1.0,2.33]; ref_g2=[0.5,0.24,0.5,1.2]
    fig=go.Figure()
    fig.add_trace(go.Bar(name="設定値",x=parts,y=vals,
        marker_color=["#2ecc71" if v<=r else "#e74c3c" for v,r in zip(vals,ref_h28)],
        text=[f"{v}" for v in vals],textposition="outside",width=0.4))
    for ref,name,color,dash in [(ref_h28,"H28省エネ基準","#e67e22","dot"),(ref_zeh,"ZEH水準","#3498db","dash"),(ref_g2,"HEAT20 G2","#9b59b6","longdash")]:
        fig.add_trace(go.Scatter(name=name,x=parts,y=ref,mode="markers+lines",
            line=dict(color=color,dash=dash,width=2),marker=dict(size=9)))
    fig.update_layout(title=dict(text="U 値比較 (設定値 vs 省エネ基準)",font=dict(size=14)),
        yaxis=dict(title="熱貫流率 (W/m²K)",rangemode="tozero"),
        legend=dict(orientation="h",yanchor="bottom",y=1.02,xanchor="right",x=1),
        height=340,margin=dict(l=50,r=10,t=60,b=40),plot_bgcolor="#fafafa",paper_bgcolor="white",bargap=0.35)
    fig.update_yaxes(showgrid=True,gridcolor="#eeeeee")
    return fig


def plot_window_area_breakdown(room) -> go.Figure:
    """部位面積の内訳ドーナツグラフ"""
    areas=room.wall_areas()
    labels=["南窓","北窓","東窓","西窓","南壁","北壁","東壁","西壁","屋根","床"]
    values=[areas["south_win"],areas["north_win"],areas["east_win"],areas["west_win"],
            areas["south_wall"],areas["north_wall"],areas["east_wall"],areas["west_wall"],areas["roof"],areas["floor"]]
    colors=(["#87ceeb","#a8d8ea","#74b9ff","#b2bec3"]+["#b0bec5","#90a4ae","#78909c","#546e7a"]+["#a1887f","#c8a96e"])
    fig=go.Figure(go.Pie(labels=labels,values=values,hole=0.45,sort=False,
        marker=dict(colors=colors,line=dict(color="white",width=1.5)),
        hovertemplate="%{label}: %{value:.2f} m²<br>(%{percent})<extra></extra>",
        textinfo="label+percent",textfont=dict(size=10)))
    fig.update_layout(title=dict(text="部位面積の内訳",font=dict(size=14)),
        height=340,margin=dict(l=10,r=10,t=50,b=10),paper_bgcolor="white",showlegend=False)
    return fig
