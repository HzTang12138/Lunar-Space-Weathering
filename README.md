[README.md](https://github.com/user-attachments/files/35782648/README.md)
# 月球太空风化：太阳风溅射与纳米铁相关光谱变化

**Lunar Space Weathering: From Solar Wind Sputtering to Spectral Alteration**

本仓库整理了一项行星与空间环境相关课程研究报告的 Python 数据分析代码、计算结果与绘图流程。项目围绕月球太空风化中的两个问题展开：**太阳风质子溅射造成的元素分馏**，以及**含还原铁的实验模拟材料表现出的反射光谱暗化与红化**。

项目使用已发表的模拟结果及公开实验光谱进行**独立的二次分析和可视化**。它不包含新开展的分子动力学（MD）模拟、原始实验测量，也不是从溅射直接预测纳米金属铁生成及光谱变化的耦合模型。

## 1. 研究内容

### Part A：富铁橄榄石的元素溅射与分馏

依据 Huang 与 Hirabayashi（2026）公开的富铁橄榄石端元 **fayalite（Fe₂SiO₄）** 溅射数据，比较 1 keV H⁺ 辐照条件下四种原子尺度表面配置：

- Pristine surface（未受撞击改造的表面）
- Crater wall（撞击坑壁）
- Crater floor（撞击坑底）
- Ejecta（撞击喷出物区域）

重新计算 Fe、Si、O 的总溅射产额，并以 Fe₂SiO₄ 初始原子分数归一化，得到元素分馏指数：

$$
E_i = \frac{Y_i / \sum_j Y_j}{x_i}
$$

其中：

$$
x_{\mathrm{Fe}} = \frac{2}{7},\quad
x_{\mathrm{Si}} = \frac{1}{7},\quad
x_{\mathrm O} = \frac{4}{7}.
$$

其中，\(Y_i\) 是元素 \(i\) 的溅射产额（atoms/incident ion），\(x_i\) 是其在初始矿物中的原子分数。\(E_i>1\) 表示该元素在**溅射出去的物质中**相对富集；\(E_i<1\) 表示相对不足。该指标**不是**残余表面的直接成分测量，也不能证明 Fe²⁺ 已转化为 Fe⁰。

在该公开数据中，Fe 的分馏指数约为 **0.533–0.655**，O 为 **1.221–1.241**；喷出物区域的三元素总溅射产额约为 pristine 的 **2.55 倍**。这些数值仅对应原始模拟条件，不能外推为月球全球统一的溅射速率。

### Part B：SG25 系列实验模拟材料的光谱比较

使用 NASA PDS/RELAB 数据库的三条反射光谱，分析原始反射率、在 700 nm 归一化后的光谱形状，以及简化颜色比值：

\[
R_{\mathrm{norm}}(\lambda)=\frac{R(\lambda)}{R(700\,\mathrm{nm})},
\qquad
C=\frac{R(1550\,\mathrm{nm})}{R(700\,\mathrm{nm})}.
\]

| 样品 | RELAB 样品编号 | 原始光谱文件 | 文献中的总 Fe 含量 |
|---|---|---|---|
| SG25.0R | SN-CMP-054 | `c2sn54.tab` | 0.00550 wt% |
| SG25.2R | SN-CMP-039 | `c2sn39.tab` | 0.2024 wt% |
| SG25.23R | SN-CMP-069 | `c2sn69.tab` | 0.3359 / 0.348 wt%（见说明） |

三条原始数据均覆盖 **300–2600 nm**，间隔 **5 nm**，共 **461 个数据点**。用于展示的图主要截取 **300–1800 nm**。三份记录中的主要测量条件一致，包括 30° 入射角、0° 探测角、Scrambler Out 与 Depolarizer Out。

**数据解释注意事项：** 上表是文献中的**总 Fe 含量**，并非直接测得的 npFe⁰ 质量分数。Noble et al.（2007）对 SG25.23 列出两个相近的 Fe 结果，目前不能唯一映射到这条 RELAB 光谱，因而保留两者、不作任意平均。所选三个样品展示的暗化与红化趋势不代表整个 SG25 系列必然单调；光学表现也可能与铁颗粒尺寸、分布及样品结构有关。

## 2. 推荐的仓库结构

```text
lunar-space-weathering-analysis/
├── README.md
├── requirements.txt
├── scripts/
│   ├── stage4_analysis.py
│   └── analyze_three_sg25.py
├── data/
│   ├── source_yields.csv
│   ├── c2sn54.tab
│   ├── c2sn39.tab
│   └── c2sn69.tab
└── figures/
    └── （运行后自行整理的 PNG / SVG 图表）
```

这是**推荐的 GitHub 组织方式**，不是声称原始 ZIP 已具有该目录结构。请按照自己的实际文件位置调整脚本中的输入或输出路径。`stage4_analysis.py` 默认从脚本所在文件夹读取 `source_yields.csv`；`analyze_three_sg25.py` 默认从脚本所在文件夹读取三份 `.tab` 文件。因此，**如果不修改代码，最简单的方法是分别把所需数据和对应脚本放在同一文件夹中**。

仓库公开时，也可以只提交 `scripts/`、计算结果和 README，在 `data/` 中用文字说明及原始数据下载链接代替再分发文件；尤其对于第三方数据，应先检查其具体许可。

## 3. 运行环境与方法

建议使用 Python 3.10 或更新版本，以及 NumPy、pandas 和 Matplotlib。Windows 用户可在 VS Code 终端安装依赖：

```powershell
py -m pip install numpy pandas matplotlib
```

然后在**脚本与对应数据文件位于同一目录**的情况下运行：

```powershell
py stage4_analysis.py
py analyze_three_sg25.py
```

如果两份脚本位于不同的文件夹，请分别切换到对应目录运行。也可以使用 `python` 代替 `py`，具体取决于本地 Python 安装方式。

### 生成的主要结果

**Part A：**

- `Figure_A1_Sputtering_Yields.png`：Fe、Si、O 的绝对溅射产额；
- `Figure_A2_Fractionation_Index.png`：化学计量归一化元素分馏指数；
- `stage4_computed_results.csv`：数值计算表。

**Part B：**

- `Figure_B1_Original_Reflectance.png`：三个样品的原始反射光谱；
- `Figure_B2_Normalized_Reflectance.png`：700 nm 归一化光谱；
- `Figure_B3_Brightness_and_Color_Ratio.png`：700 nm 亮度与 1550/700 nm 颜色比值；
- `SG25_Three_Samples_Metrics.csv`：光谱指标汇总；
- `SG25_Three_Samples_Spectra.csv`：处理后的光谱数据。

原始 `analyze_three_sg25.py` 会将光谱结果写入脚本所在目录下的 `Lunar_Stage5_Three_SG25_Final/` 文件夹，并额外生成 SVG 图像及 ZIP 包。可以根据需要更改保存路径或去掉图底部的注释文字。

## 4. 数据来源与参考文献

1. **Huang & Hirabayashi (2026)**. *Coupled Space Weathering: Nanophase Iron Formation by Micrometeoroid Impact and Solar Wind Sputtering*. *Geophysical Research Letters*. DOI: https://doi.org/10.1029/2025GL118718  
   配套数据：https://zenodo.org/records/18246651
2. **Noble, S. K., Pieters, C. M., & Keller, L. P. (2007)**. *An Experimental Approach to Understanding the Optical Effects of Space Weathering*. *Icarus, 192*(2), 629–642. DOI: https://doi.org/10.1016/j.icarus.2007.07.021
3. **NASA PDS / RELAB Spectral Library**：https://pds-speclib.rsl.wustl.edu/
4. **Shen et al. (2024)**. *Separate effects of irradiation and impacts on lunar metallic iron formation observed in Chang’e-5 samples*. *Nature Astronomy*. DOI: https://doi.org/10.1038/s41550-024-02300-0

原始数据与原始研究成果归各数据提供方、论文作者及相关机构所有。本仓库中的再分析结果并不代表这些机构对项目的认可。

## 5. 研究范围与局限

- Part A 是对已发表的溅射产额进行计算与比较，**不是重新运行 MD 模拟**；其中的撞击改造表面来自原始研究。
- Part B 是实验模拟材料的光谱比较，**不是新的月壤实测结果**，也不直接测定纳米金属铁的含量。
- 元素分馏、金属铁形成与反射光谱变化属于相关但不同的过程；本项目**不构成耦合预测模型**。
- 微陨石撞击、熔融、蒸发、矿物差异、粒径与暴露历史等因素，均可能影响真实月球风化过程；本项目不试图为太阳风和撞击赋予统一的贡献百分比。

## 6. 代码使用、署名与 AI 辅助说明

本项目的 Python 分析脚本在 **OpenAI ChatGPT** 辅助下形成，并由项目作者在 **Visual Studio Code** 环境中执行、核验和调整。研究数据、论文与图表所依据的原始工作均已列出引用来源。

建议公开仓库前分别核实第三方数据和插图的再分发许可。**只有有权授权的原创代码和材料，才适合由仓库所有者自行选择 MIT 等开源许可证**；该许可证不会自动适用于第三方数据、论文图片或出版物。

> 本仓库用于学术学习、课程研究与可重复性展示。引用或复用数据与研究结论时，请优先引用原始论文及其数据记录。
