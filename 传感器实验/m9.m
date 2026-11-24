% 光纤位移传感器位移-电压数据处理（1mm量程灵敏度+非线性误差分析）
clear; clc; close all;

%% 1. 输入实验数据（单行写法，避免维度错误）
% 位移X (mm)：严格按表格顺序排列，共34个数据点
X = [0,0.1,0.2,0.3,0.4,0.5,0.6,0.7,0.8,0.9,...
     1.0,1.1,1.2,1.3,1.4,1.5,1.6,1.7,1.8,1.9,...
     2.0,2.1,2.2,2.3,2.4,2.5,2.6,2.7,2.9,3.1,...
     3.6,4.1,4.6,5.1];
% 输出电压V (V)：与X一一对应
V = [0,0.106,0.240,0.344,0.467,0.581,0.688,0.786,0.883,0.989,...
     1.077,1.162,1.240,1.310,1.378,1.439,1.493,1.540,1.584,1.622,...
     1.657,1.683,1.703,1.724,1.743,1.755,1.760,1.758,1.743,1.733,...
     1.640,1.520,1.375,1.237];

%% 2. 提取1mm量程数据（0~1mm，核心分析区间）
idx_1mm = (X >= 0) & (X <= 1.0);  % 1mm量程索引
X_1mm = X(idx_1mm);               % 1mm量程位移
V_1mm = V(idx_1mm);               % 1mm量程电压

%% 3. 1mm量程线性拟合（计算灵敏度）
p_1mm = polyfit(X_1mm, V_1mm, 1); % 一阶线性拟合
k_1mm = p_1mm(1);                 % 灵敏度 (V/mm)
b_1mm = p_1mm(2);                 % 拟合截距
V_1mm_fit = polyval(p_1mm, X_1mm);% 1mm量程拟合电压

%% 4. 计算1mm量程的非线性误差
max_abs_error = max(abs(V_1mm - V_1mm_fit));  % 最大绝对误差 (V)
FS_V_1mm = polyval(p_1mm, 1.0) - polyval(p_1mm, 0);  % 1mm满量程输出 (V)
nonlinear_error = (max_abs_error / FS_V_1mm) * 100;   % 非线性误差 (%)

%% 5. 绘制位移特性曲线（美化+中文显示）
figure('Position', [100, 100, 900, 600]);
hold on; grid on; grid minor;

% 绘制全量程实测数据点
scatter(X, V, 80, [0.2, 0.4, 0.8], 'filled', 'MarkerEdgeColor', [0, 0, 0]);
% 绘制1mm量程线性拟合直线（红色粗线）
plot(X_1mm, V_1mm_fit, 'Color', [0.8, 0.2, 0.2], 'LineWidth', 2.5);

% 坐标轴配置（适配数据范围）
xlim([-0.2, 5.5]);         % 位移范围（略超实测值）
ylim([-0.1, 1.9]);         % 电压范围（适配极值）
xticks(-0.2:0.2:5.5);      % X轴刻度：每0.2mm一个
yticks(0:0.2:1.9);         % Y轴刻度：每0.2V一个

% 中文显示+字体美化（全系统兼容）
set(gca, 'FontName','Microsoft YaHei','FontSize',12,'LineWidth',1);
xlabel('位移 X / mm', 'FontWeight','bold','FontSize',14,'FontName','Microsoft YaHei');
ylabel('输出电压 V / V', 'FontWeight','bold','FontSize',14,'FontName','Microsoft YaHei');
title('光纤位移传感器位移-电压特性曲线（1mm量程线性拟合）',...
      'FontWeight','bold','Color',[0.3,0.3,0.3],'FontName','Microsoft YaHei');

% 标注1mm量程关键参数
text(2.5, 0.5, sprintf('1mm量程（0~1mm）：\n灵敏度=%.4f V/mm\n非线性误差=%.4f %%',k_1mm,nonlinear_error),...
     'FontName','Microsoft YaHei','FontSize',11,'BackgroundColor','white');

% 图例
legend({'全量程实测数据点','1mm量程线性拟合直线'},...
       'Location','southeast','FontSize',11,'FontName','Microsoft YaHei');
box on;

%% 6. 输出核心结果（实验报告专用）
fprintf('=====================================\n');
fprintf('光纤位移传感器数据分析结果\n');
fprintf('=====================================\n');
fprintf('1. 1mm量程（0~1mm）核心参数：\n');
fprintf('   - 线性拟合公式：V = %.4f × X + %.4f (V)\n', k_1mm, b_1mm);
fprintf('   - 灵敏度：S = %.4f V/mm（位移每变化1mm，电压变化%.4f V）；\n', k_1mm, k_1mm);
fprintf('   - 最大绝对误差：ΔV_max = %.4f V；\n', max_abs_error);
fprintf('   - 1mm满量程输出：%.4f V；\n', FS_V_1mm);
fprintf('   - 非线性误差：δ = %.4f %%\n', nonlinear_error);
fprintf('2. 位移特性曲线趋势：\n');
fprintf('   - 0~2.6mm：电压随位移增大而上升（2.6mm达峰值1.760V）；\n');
fprintf('   - >2.6mm：电压随位移增大而下降（光束发散导致反射光强减弱）。\n');
fprintf('=====================================\n');