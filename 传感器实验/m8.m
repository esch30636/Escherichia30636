% 电涡流传感器位移-电压数据处理（线性区域+灵敏度+线性度分析）
clear; clc; close all;

%% 1. 输入实验数据（单行写法，避免维度错误）
% 位移X (mm)：严格按表格顺序排列，共20个数据点
X = [0,0.3,0.6,0.9,1.2,1.5,1.8,2.1,2.4,2.7,3.0,3.3,3.6,3.9,4.2,4.5,4.8,5.1,5.4,5.7];
% 电压V (V)：与X一一对应
V = [0,0.104,0.320,0.568,0.840,1.135,1.438,1.754,2.05,2.35,2.66,2.94,3.21,3.46,3.70,3.92,4.07,4.06,4.05,4.05];

%% 2. 步骤1：识别线性区域（基于数据趋势）
% 可视化判断：0~4.5mm电压随位移线性增长，4.5mm后电压饱和（几乎不变），因此：
linear_X_range = [0.4, 4.5];  % 全线性区域：0~4.5mm
linear_idx = (X >= linear_X_range(1)) & (X <= linear_X_range(2));  % 线性区索引
X_linear = X(linear_idx);   % 线性区位移
V_linear = V(linear_idx);   % 线性区电压

% 提取3mm测量范围数据（0~3mm，用户指定分析区间）
range_3mm = [0, 3.0];
idx_3mm = (X >= range_3mm(1)) & (X <= range_3mm(2));
X_3mm = X(idx_3mm);
V_3mm = V(idx_3mm);

%% 3. 步骤2：3mm范围线性拟合（计算灵敏度）
p_3mm = polyfit(X_3mm, V_3mm, 1);  % 一阶线性拟合
k_3mm = p_3mm(1);                  % 灵敏度 (V/mm)
b_3mm = p_3mm(2);                  % 拟合截距
V_3mm_fit = polyval(p_3mm, X_3mm); % 3mm范围拟合电压

%% 4. 步骤3：计算3mm范围的线性度（非线性误差）
max_abs_error = max(abs(V_3mm - V_3mm_fit));  % 最大绝对误差 (V)
FS_V_3mm = polyval(p_3mm, 3.0) - polyval(p_3mm, 0);  % 3mm满量程输出 (V)
linearity = (max_abs_error / FS_V_3mm) * 100;        % 线性度（非线性误差，%）

%% 5. 步骤4：确定最佳工作点（线性段中点）
% 全线性区（0~4.5mm）中点：位移=2.25mm，电压=对应拟合值
best_X = (linear_X_range(1) + linear_X_range(2)) / 2;  % 最佳工作点位移
best_V = polyval(polyfit(X_linear, V_linear, 1), best_X);  % 最佳工作点电压

%% 6. 绘图（美化+中文显示+关键信息标注）
figure('Position', [100, 100, 900, 600]);
hold on; grid on; grid minor;

% 绘制全量程实测数据点
scatter(X, V, 80, [0.2, 0.4, 0.8], 'filled', 'MarkerEdgeColor', [0, 0, 0]);
% 绘制3mm范围线性拟合直线（红色粗线）
plot(X_3mm, V_3mm_fit, 'Color', [0.8, 0.2, 0.2], 'LineWidth', 2.5);
% 标注线性区域和最佳工作点
scatter(best_X, best_V, 100, [1,0,0], 'filled', 'MarkerEdgeColor', [0,0,0]); % 最佳工作点红点

% 坐标轴配置
xlim([-0.5, 6]);         % 位移范围（略超实测值）
ylim([-0.2, 4.5]);       % 电压范围（适配极值）
xticks(-0.5:0.3:6);      % X轴刻度：每0.3mm一个
yticks(0:0.5:4.5);       % Y轴刻度：每0.5V一个
set(gca, 'FontName','Microsoft YaHei','FontSize',12,'LineWidth',1);

% 标签与标题
xlabel('位移 X / mm', 'FontWeight','bold','FontSize',14,'FontName','Microsoft YaHei');
ylabel('输出电压 V / V', 'FontWeight','bold','FontSize',14,'FontName','Microsoft YaHei');
title('电涡流传感器位移-电压(V-X)曲线（线性区域+最佳工作点）',...
      'FontWeight','bold','Color',[0.3,0.3,0.3],'FontName','Microsoft YaHei');

% 标注关键信息
text(0.5, 4.0, ...
     sprintf('线性区域：0.4~4.5mm\n最佳工作点：X=%.2fmm, V=%.3fV\n3mm范围灵敏度：%.4f V/mm\n3mm范围线性度：%.4f %%',...
     best_X, best_V, k_3mm, linearity),...
     'FontName','Microsoft YaHei','FontSize',11,'BackgroundColor','white');

% 图例
legend({'全量程实测数据点','3mm范围线性拟合直线','最佳工作点'},...
       'Location','southeast','FontSize',11,'FontName','Microsoft YaHei');
box on;

%% 7. 输出核心结果（实验报告专用）
fprintf('=====================================\n');
fprintf('电涡流传感器数据分析结果\n');
fprintf('=====================================\n');
fprintf('1. 线性区域识别：\n');
fprintf('   - 全线性区域：X ∈ [0.4, 4.5] mm（4.5mm后电压饱和，偏离线性）；\n');
fprintf('   - 3mm分析范围：X ∈ [0, 3.0] mm（完全处于线性区内）。\n');
fprintf('2. 最佳工作点（线性段中点）：\n');
fprintf('   - 位移：%.2f mm，对应电压：%.3f V。\n', best_X, best_V);
fprintf('3. 3mm测量范围核心参数：\n');
fprintf('   - 线性拟合公式：V = %.4f × X + %.4f (V)\n', k_3mm, b_3mm);
fprintf('   - 灵敏度：S = %.4f V/mm（位移每变化1mm，电压变化%.4f V）；\n', k_3mm, k_3mm);
fprintf('   - 最大绝对误差：ΔV_max = %.4f V；\n', max_abs_error);
fprintf('   - 3mm满量程输出：%.4f V；\n', FS_V_3mm);
fprintf('   - 线性度（非线性误差）：δ = %.4f %%。\n', linearity);
fprintf('=====================================\n');