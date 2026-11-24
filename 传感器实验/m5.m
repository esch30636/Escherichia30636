% 电容传感器位移-电压数据处理与美化绘图（彻底修复vertcat错误）
clear; clc; close all;

%% 1. 输入实验数据（单行写法，完全避免维度拼接错误）
% 位移X (mm)：52个数据点，单行紧凑排列
X = [-5.0,-4.8,-4.6,-4.4,-4.2,-4.0,-3.8,-3.6,-3.4,-3.2,-3.0,-2.8,-2.6,-2.4,-2.2,-2.0,-1.8,-1.6,-1.4,-1.2,-1.0,-0.8,-0.6,-0.4,-0.2,0,0,0.2,0.4,0.6,0.8,1.0,1.2,1.4,1.6,1.8,2.0,2.2,2.4,2.6,2.8,3.0,3.2,3.4,3.6,3.8,4.0,4.2,4.4,4.6,4.8,5.0];

% 电压V (mV)：与X一一对应，52个数据点单行排列
V = [-588,-573,-546,-527,-504,-487,-460,-432,-410,-387,-367,-346,-320,-290,-265,-240,-218,-194.5,-169.3,-145.6,-120.5,-96.6,-72.4,-48.5,-25.0,-0.4,-0.4,31.5,62.2,90.6,121.1,145.0,173.9,201,230,255,291,317,345,377,407,438,468,497,529,560,592,622,653,683,713,744];

%% 2. 线性拟合（y = kx + b，k为灵敏度，单位：mV/mm）
p = polyfit(X, V, 1);       % 一阶线性拟合
k = p(1);                   % 灵敏度（mV/mm）
b = p(2);                   % 拟合截距
V_fit = polyval(p, X);      % 拟合电压值

%% 3. 计算关键性能参数
max_error = max(abs(V - V_fit));  % 最大绝对误差（mV）
X_F_neg = -5.0;                 % 负向满量程位移
X_F_pos = 5.0;                  % 正向满量程位移
y_F_neg = polyval(p, X_F_neg);  % 负向满量程拟合电压
y_F_pos = polyval(p, X_F_pos);  % 正向满量程拟合电压
y_F_full_range = y_F_pos - y_F_neg; % 全量程输出范围
linear_error = (max_error / y_F_full_range) * 100;  % 线性误差（%）

%% 4. 绘图（美化+中文显示，无乱码）
figure('Position', [100, 100, 900, 600]);  % 窗口位置/大小
hold on; grid on; grid minor;              % 显示网格+细分网格

% 绘制实测数据点（蓝色填充，黑色边框）
scatter(X, V, 80, [0.2, 0.4, 0.8], 'filled', 'MarkerEdgeColor', [0, 0, 0]);

% 绘制线性拟合直线（橙色粗线）
plot(X, V_fit, 'Color', [1, 0.6, 0.2], 'LineWidth', 2.5);

% 坐标轴范围/刻度优化
xlim([-6, 6]);          % 位移范围（略超实测值）
ylim([-650, 800]);      % 电压范围（适配极值）
xticks(-6:1:6);         % X轴刻度：每1mm一个
yticks(-600:100:800);   % Y轴刻度：每100mV一个

% 中文显示+字体美化（全系统兼容）
set(gca, 'FontName','Microsoft YaHei','FontSize',12,'LineWidth',1);

% 坐标轴标签（加粗+大字号）
xlabel('位移 X / mm', 'FontWeight','bold','FontSize',14,'FontName','Microsoft YaHei');
ylabel('输出电压 V / mV', 'FontWeight','bold','FontSize',14,'FontName','Microsoft YaHei');

% 图标题（含拟合公式）
title(sprintf('电容传感器位移-电压关系（线性拟合：V = %.4fX + %.4f）',k,b),...
      'FontWeight','bold','Color',[0.3,0.3,0.3],'FontName','Microsoft YaHei');

% 图例（不遮挡数据）
legend({'实测数据点',sprintf('线性拟合直线 (灵敏度=%.4f mV/mm)',k)},...
       'Location','southeast','FontSize',11,'FontName','Microsoft YaHei');
box on;  % 显示坐标轴外框

%% 5. 输出关键结果（中文标注）
fprintf('=====================================\n');
fprintf('电容传感器数据处理结果\n');
fprintf('=====================================\n');
fprintf('1. 线性拟合公式：V = %.4f × X + %.4f （单位：mV）\n',k,b);
fprintf('2. 传感器灵敏度：S = %.4f mV/mm\n',k);
fprintf('3. 最大绝对误差：ΔV_max = %.4f mV\n',max_error);
fprintf('4. 全量程位移范围：%.1f ~ %.1f mm\n',X_F_neg,X_F_pos);
fprintf('5. 全量程输出范围：%.4f ~ %.4f mV（拟合值）\n',y_F_neg,y_F_pos);
fprintf('6. 线性误差（相对满量程）：δ = %.4f %%\n',linear_error);
fprintf('=====================================\n');