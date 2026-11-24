% 霍尔传感器位移-电压数据处理（线性范围+非线性误差分析）
clear; clc; close all;

%% 1. 输入实验数据（单行写法，避免维度错误，共51个数据点）
% 位移X (mm)：严格按表格顺序排列
X = [
    -5.0,-4.8,-4.6,-4.4,-4.2,-4.0,-3.8,-3.6,-3.4,-3.2,-3.0,-2.8,-2.6,-2.4,-2.2,-2.0,-1.8,-1.6,-1.4,-1.2,-1.0,-0.8,-0.6,-0.4,-0.2,0,0.2,0.4,0.6,0.8,1.0,1.2,1.4,1.6,1.8,2.0,2.2,2.4,2.6,2.7,2.9,3.1,3.3,3.5,3.7,3.9,4.1,4.3,4.5,4.7,4.9
];

% 电压V (mV)：与X一一对应
V = [
    -3530,-3530,-3530,-3520,-3490,-3430,-3350,-3280,-3200,-3110,-3000,-2840,-2650,-2450,-2230,-2030,-1824,-1615,-1406,-1203,-1004,-800,-597,-397,-196.8,0,195.7,395,593,788,985,1181,1375,1569,1758,1949,2110,2260,2410,2430,2500,2560,2620,2690,2750,2810,2870,2920,2970,3020,3060
];

%% 2. 步骤1：绘制V-X全量程曲线（可视化整体趋势）
figure('Position', [100, 100, 900, 600]);
hold on; grid on; grid minor;

% 绘制实测数据点（蓝色填充，黑色边框）
scatter(X, V, 80, [0.2, 0.4, 0.8], 'filled', 'MarkerEdgeColor', [0, 0, 0]);

% 坐标轴与中文配置
xlim([-6, 5.5]); ylim([-4000, 3500]);
xticks(-6:0.5:5); yticks(-4000:500:3500);
set(gca, 'FontName','Microsoft YaHei','FontSize',12,'LineWidth',1);
xlabel('位移 X / mm', 'FontWeight','bold','FontSize',14,'FontName','Microsoft YaHei');
ylabel('输出电压 V / mV', 'FontWeight','bold','FontSize',14,'FontName','Microsoft YaHei');
title('霍尔传感器位移-电压(V-X)全量程曲线',...
      'FontWeight','bold','Color',[0.3,0.3,0.3],'FontName','Microsoft YaHei');
box on;

%% 3. 步骤2：分析线性测量范围（基于数据趋势）
% 观察数据趋势：
% - 负向：X < -3mm时（如-5~-3.2mm）电压几乎不变，偏离线性；
% - 正向：X > 2.6mm时（如2.7~4.9mm）电压增长放缓，偏离线性；
% 提取核心线性段：X ∈ [-3, 2.6] mm（此区间电压与位移近似线性）
linear_X_idx = (X >= -3) & (X <= 2.5);  % 线性段索引
X_linear = X(linear_X_idx);             % 线性段位移
V_linear = V(linear_X_idx);             % 线性段电压

% 线性段拟合（y = kx + b）
p_linear = polyfit(X_linear, V_linear, 1);
k_linear = p_linear(1);  % 线性段灵敏度 (mV/mm)
b_linear = p_linear(2);  % 线性段截距
V_linear_fit = polyval(p_linear, X_linear);

% 绘制线性拟合段（红色粗线，标注线性范围）
plot(X_linear, V_linear_fit, 'Color', [0.8, 0.2, 0.2], 'LineWidth', 2.5);
% 标注线性范围
text(-2, -1000, sprintf('线性测量范围：X ∈ [-3, 2.5] mm\n灵敏度：%.2f mV/mm',k_linear),...
     'FontName','Microsoft YaHei','FontSize',11,'BackgroundColor','white');
% 图例
legend({'实测数据点','线性段拟合直线'},'Location','southeast','FontSize',11,'FontName','Microsoft YaHei');

%% 4. 步骤3：计算±3mm范围内的非线性误差
% 提取±3mm内的所有数据（X ∈ [-3, 3]）
error_X_idx = (X >= -3) & (X <= 3);
X_error = X(error_X_idx);
V_error = V(error_X_idx);

% 对±3mm数据做线性拟合
p_error = polyfit(X_error, V_error, 1);
V_error_fit = polyval(p_error, X_error);

% 非线性误差计算（核心公式）
max_abs_error = max(abs(V_error - V_error_fit));  % 最大绝对误差
FS_V = polyval(p_error, 3) - polyval(p_error, -3);% ±3mm满量程输出
nonlinear_error = (max_abs_error / FS_V) * 100;   % 非线性误差（%FS）

%% 5. 输出关键分析结果
fprintf('=====================================\n');
fprintf('霍尔传感器数据分析结果\n');
fprintf('=====================================\n');
fprintf('1. 线性测量范围：X ∈ [-3.0, 2.5] mm（此区间电压与位移线性度最优）\n');
fprintf('   - 线性段灵敏度：%.2f mV/mm\n', k_linear);
fprintf('   - 线性段拟合公式：V = %.2f × X + %.2f (mV)\n', k_linear, b_linear);
fprintf('2. ±3mm范围内非线性误差分析：\n');
fprintf('   - ±3mm满量程输出：%.2f mV\n', FS_V);
fprintf('   - 最大绝对误差：%.2f mV\n', max_abs_error);
fprintf('   - 非线性误差（相对满量程）：%.4f %%FS\n', nonlinear_error);
fprintf('=====================================\n');

%% 6. （可选）绘制±3mm区间放大图（更清晰看非线性）
figure('Position', [200, 200, 900, 600]);
hold on; grid on; grid minor;
scatter(X_error, V_error, 80, [0.2, 0.4, 0.8], 'filled', 'MarkerEdgeColor', [0, 0, 0]);
plot(X_error, V_error_fit, 'Color', [0.8, 0.2, 0.2], 'LineWidth', 2.5);

% 坐标轴配置
xlim([-3.5, 3.5]); ylim([-3500, 3000]);
xticks(-3:0.2:3);
set(gca, 'FontName','Microsoft YaHei','FontSize',12,'LineWidth',1);
xlabel('位移 X / mm', 'FontWeight','bold','FontSize',14,'FontName','Microsoft YaHei');
ylabel('输出电压 V / mV', 'FontWeight','bold','FontSize',14,'FontName','Microsoft YaHei');
title('霍尔传感器±3mm区间位移-电压曲线（含线性拟合）',...
      'FontWeight','bold','Color',[0.3,0.3,0.3],'FontName','Microsoft YaHei');
legend({'实测数据点','±3mm线性拟合直线'},'Location','southeast','FontSize',11,'FontName','Microsoft YaHei');
box on;