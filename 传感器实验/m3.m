% 全桥数据处理与绘图分析
clear; clc; close all;

%% 1. 输入全桥实验数据
weight = [0, 20.0, 40.0, 60.0, 80.0, 100.0, 120.0, 140.0, 160.0, 180.0, 200.0];  % 重量(g)
voltage = [0, 19.8, 40.0, 60.0, 80.3, 100.3, 120.8, 141.4, 161.3, 181.2, 201.0]; % 全桥电压数据(mV)

%% 2. 线性拟合（y = kx + b，k为灵敏度）
p = polyfit(weight, voltage, 1);
k = p(1);  % 灵敏度 S (mV/g)
b = p(2);  % 截距
voltage_fit = polyval(p, weight);  % 拟合电压值

%% 3. 计算关键参数
max_error = max(abs(voltage - voltage_fit));  % 最大误差
y_F = polyval(p, 200);  % 满量程拟合电压
linear_error = (max_error / y_F) * 100;  % 线性误差

%% 4. 绘图（支持中文显示）
figure('Position', [100, 100, 800, 600]);
hold on; grid on; grid minor;

% 绘制实测数据点
scatter(weight, voltage, 100, [0.1, 0.6, 0.3], 'filled', 'MarkerEdgeColor', [0, 0, 0]);

% 绘制拟合直线
plot(weight, voltage_fit, 'Color', [0.8, 0.2, 0.2], 'LineWidth', 2.5);

% 设置坐标轴（适配全桥数据范围）
xlim([-10, 210]);
ylim([-5, 210]);  % 调整y轴范围以适应全桥电压
xticks(0:20:200);
yticks(0:20:210);  % 调整y轴刻度间隔

% 设置字体与标签（支持中文）
set(gca, ...
    'FontName', 'SimHei', ...
    'FontSize', 12, ...
    'TitleFontSizeMultiplier', 1.33, ...
    'TitleFontWeight', 'bold');

xlabel('重量 / g', 'FontWeight', 'bold', 'FontSize', 14, 'FontName', 'SimHei');
ylabel('输出电压 / mV', 'FontWeight', 'bold', 'FontSize', 14, 'FontName', 'SimHei');

% 图标题（更新为全桥）
title(sprintf('全桥重量-电压关系', k), ...
      'FontWeight', 'bold', 'Color', [0.3, 0.3, 0.3], 'FontName', 'SimHei');

% 图例
legend({sprintf('实测数据', length(weight)), ...
        sprintf('线性拟合: y = %.4fx  %.4f', k, b)}, ...
        'Location', 'southeast', ...
        'FontSize', 11, ...
        'FontName', 'SimHei');

% 调整坐标轴边框
box on;
ax = gca;
ax.LineWidth = 1;

%% 5. 输出关键结果
fprintf('\n全桥数据处理结果\n');
fprintf('\n1. 线性拟合关系: y = %.4f x + %.4f\n', k, b);
fprintf('2. 灵敏度 S = %.4f mV/g\n', k);
fprintf('3. 最大误差 Δm = %.4f mV\n', max_error);
fprintf('4. 满量程输出 y_F = %.4f mV\n', y_F);
fprintf('5. 线性误差 δf₁ = %.4f%%\n', linear_error);
