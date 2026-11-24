clear; clc; close all;

x = [0.0, 20.0, 40.0, 60.0, 80.0, 100.0, 120.0, 140.0, 160.0, 180.0, 200.0]; % 重量(g)
% 电压数据(mV)：行=测量次数（正1/反1/正2/反2/正3/反3），列=对应重量点
y = [
    0.0,    19.9, 39.8, 59.6, 79.6, 99.7, 119.8, 139.9, 159.7, 179.6, 200.0;  % 正1
   -0.3,    19.3, 39.2, 59.2, 79.5, 99.5, 119.4, 139.3, 159.2, 179.1, 200.0;  % 反1
   -0.3,    19.2, 39.0, 58.9, 78.4, 98.3, 118.3, 138.7, 158.6, 178.5, 198.4;  % 正2
   -0.6,    19.1, 39.1, 59.0, 78.9, 98.8, 118.7, 138.6, 158.9, 178.7, 198.4;  % 反2
   -0.6,    18.9, 38.7, 58.6, 78.5, 98.4, 118.3, 138.1, 158.2, 178.6, 198.4;  % 正3
   -0.4,    19.4, 39.3, 59.2, 79.0, 98.9, 118.7, 138.6, 158.9, 178.8, 198.4   % 反3
];

y_pos = mean(y([1,3,5], :), 1);  % 正向测量平均值（正1/正2/正3平均）
y_neg = mean(y([2,4,6], :), 1);  % 反向测量平均值（反1/反2/反3平均）
y_avg = mean(y, 1);              % 所有6次测量的总体平均值

fprintf('\n【1. 各重量点分类平均值计算结果（单位：mV）】\n');
fprintf('----------------------------------------------------------------------\n');
fprintf('重量(g)    正向平均值    反向平均值    总体平均值    \n');
fprintf('----------------------------------------------------------------------\n');
for i = 1:length(x)
    fprintf('%6.1f      %8.4f      %8.4f      %8.4f\n', ...
            x(i), y_pos(i), y_neg(i), y_avg(i));
end

coeff_ls = polyfit(x, y_avg, 1);  % 拟合系数：coeff_ls(1)=k（斜率），coeff_ls(2)=b（截距）
k = coeff_ls(1);                  % 拟合斜率（灵敏度相关）
b = coeff_ls(2);                  % 拟合截距
y_fit_ls = polyval(coeff_ls, x);  % 每个重量点对应的拟合电压值
Y_Fs = y_fit_ls(end) - y_fit_ls(1);  % 满量程输出（拟合线首尾差值）
delta_Y_per_point = abs(y_avg - y_fit_ls);  % 各点总体平均值与拟合值的偏差
delta_Y_max = max(delta_Y_per_point);       % 最大偏差（非线性误差用）
delta_Y_max_idx = find(delta_Y_per_point == delta_Y_max);  % 最大偏差对应的重量点索引

fprintf('\n【2. 线性拟合计算结果】\n');
fprintf('----------------------------------------------------------------------\n');
fprintf('拟合方程：y = %.4f x + (%.4f)\n', k, b);  % 修正截距符号显示
fprintf('满量程输出 Y_Fs = %.4f mV（拟合线200g对应值 - 0g对应值）\n', Y_Fs);
fprintf('----------------------------------------------------------------------\n');
fprintf('重量(g)    总体平均值(mV)    拟合值(mV)    偏差绝对值(mV)\n');
fprintf('----------------------------------------------------------------------\n');
for i = 1:length(x)
    fprintf('%6.1f          %8.4f        %8.4f        %8.4f\n', ...
            x(i), y_avg(i), y_fit_ls(i), delta_Y_per_point(i));
end
fprintf('----------------------------------------------------------------------\n');
fprintf('最大偏差 ΔY_max = %.4f mV（对应重量：%.1f g）\n', delta_Y_max, x(delta_Y_max_idx));

sigma_per_point = std(y, 0, 1);  % 每个重量点6次测量的标准差（0=除以n-1，无偏估计）
sigma_max = max(sigma_per_point);% 最大标准差（重复性误差用）
sigma_max_idx = find(sigma_per_point == sigma_max);  % 最大标准差对应的重量点索引

fprintf('\n【3. 重复性计算结果（各点6次测量标准差）】\n');
fprintf('----------------------------------------------------------------------\n');
fprintf('重量(g)    6次测量标准差(mV)    \n');
fprintf('----------------------------------------------------------------------\n');
for i = 1:length(x)
    fprintf('%6.1f          %8.4f\n', x(i), sigma_per_point(i));
end
fprintf('----------------------------------------------------------------------\n');
fprintf('最大标准差 σ_max = %.4f mV（对应重量：%.1f g）\n', sigma_max, x(sigma_max_idx));

delta_H_per_point = abs(y_pos - y_neg);  % 各重量点正向平均与反向平均的偏差绝对值
delta_H_max = max(delta_H_per_point);    % 最大迟滞偏差（迟滞误差用）
delta_H_max_idx = find(delta_H_per_point == delta_H_max);  % 最大迟滞偏差对应的重量点索引

fprintf('\n【4. 迟滞偏差计算结果】\n');
fprintf('----------------------------------------------------------------------\n');
fprintf('重量(g)    正向平均值(mV)    反向平均值(mV)    迟滞偏差绝对值(mV)\n');
fprintf('----------------------------------------------------------------------\n');
for i = 1:length(x)
    fprintf('%6.1f          %8.4f        %8.4f        %8.4f\n', ...
            x(i), y_pos(i), y_neg(i), delta_H_per_point(i));
end
fprintf('----------------------------------------------------------------------\n');
fprintf('最大迟滞偏差 ΔH_max = %.4f mV（对应重量：%.1f g）\n', delta_H_max, x(delta_H_max_idx));

% 6.1 非线性误差
delta_L = (delta_Y_max / Y_Fs) * 100;  % 非线性误差（百分比）
% 6.2 重复性误差（λ=2和λ=3）
delta_k2 = (2 * sigma_max / Y_Fs) * 100;  % λ=2时重复性误差
delta_k3 = (3 * sigma_max / Y_Fs) * 100;  % λ=3时重复性误差
% 6.3 迟滞误差
delta_H = (delta_H_max / Y_Fs) * 100;  % 迟滞误差（百分比）
% 6.4 测量系统误差（合成误差）
delta_sys2 = sqrt(delta_L^2 + delta_k2^2 + delta_H^2);  % λ=2时系统误差
delta_sys3 = sqrt(delta_L^2 + delta_k3^2 + delta_H^2);  % λ=3时系统误差
% 6.5 最大绝对误差与引用误差
delta_y_max = sigma_max;  % 最大绝对误差（取最大标准差）
delta_ref = (delta_y_max / Y_Fs) * 100;  % 引用误差（百分比）

fprintf('\n【5. 最终误差计算结果（单位：%）】\n');
fprintf('----------------------------------------------------------------------\n');
fprintf('1. 非线性误差 δ_L = (ΔY_max / Y_Fs) × 100%% = (%.4f / %.4f) × 100%% = %.4f%%\n', ...
        delta_Y_max, Y_Fs, delta_L);
fprintf('2. 重复性误差 δ_k：\n');
fprintf('   - λ=2：δ_k2 = (2×σ_max / Y_Fs) × 100%% = (2×%.4f / %.4f) × 100%% = %.4f%%\n', ...
        sigma_max, Y_Fs, delta_k2);
fprintf('   - λ=3：δ_k3 = (3×σ_max / Y_Fs) × 100%% = (3×%.4f / %.4f) × 100%% = %.4f%%\n', ...
        sigma_max, Y_Fs, delta_k3);
fprintf('3. 迟滞误差 δ_H = (ΔH_max / Y_Fs) × 100%% = (%.4f / %.4f) × 100%% = %.4f%%\n', ...
        delta_H_max, Y_Fs, delta_H);
fprintf('4. 测量系统误差 δ（合成误差，平方和开根号）：\n');
fprintf('   - λ=2：δ_sys2 = √(%.4f² + %.4f² + %.4f²) = %.4f%%\n', ...
        delta_L, delta_k2, delta_H, delta_sys2);
fprintf('   - λ=3：δ_sys3 = √(%.4f² + %.4f² + %.4f²) = %.4f%%\n', ...
        delta_L, delta_k3, delta_H, delta_sys3);
fprintf('5. 最大绝对误差 Δy_max = σ_max = %.4f mV\n', delta_y_max);
fprintf('6. 引用误差 δ_ref = (Δy_max / Y_Fs) × 100%% = (%.4f / %.4f) × 100%% = %.4f%%\n', ...
        delta_y_max, Y_Fs, delta_ref);

figure('Position', [150, 150, 900, 600]);
hold on; grid on; grid minor;
% 绘制正向/反向/总体平均值
plot(x, y_pos, 'g^-', 'MarkerSize', 6, 'LineWidth', 1.2, 'DisplayName', '正向平均');
plot(x, y_neg, 'bs-', 'MarkerSize', 6, 'LineWidth', 1.2, 'DisplayName', '反向平均');
plot(x, y_avg, 'ro-', 'MarkerSize', 8, 'LineWidth', 1.5, 'DisplayName', '总体平均');
% 绘制线性拟合线
plot(x, y_fit_ls, 'r--', 'LineWidth', 2, 'DisplayName', sprintf('拟合线: y=%.4fx%.4f', k, b));
% 标注最大偏差点
hold on;
plot(x(delta_Y_max_idx), y_avg(delta_Y_max_idx), 'mo', 'MarkerSize', 10, 'MarkerFaceColor', 'm');
text(x(delta_Y_max_idx)+5, y_avg(delta_Y_max_idx)+2, ...
     sprintf('最大偏差: %.4f mV', delta_Y_max), 'FontName', 'SimHei', 'FontSize', 10);

% 坐标轴与标签设置
xlim([-5, 205]); ylim([-1.5, 202]);
xticks(0:20:200); yticks(-2:10:202);
set(gca, 'FontName', 'SimHei', 'FontSize', 11);
xlabel('重量 (g)', 'FontName', 'SimHei', 'FontSize', 14, 'FontWeight', 'bold');
ylabel('输出电压 (mV)', 'FontName', 'SimHei', 'FontSize', 14, 'FontWeight', 'bold');
title('电子秤称重实验-重量-电压关系（含中间计算值标注）', ...
      'FontName', 'SimHei', 'FontSize', 16, 'FontWeight', 'bold', 'Color', [0.2, 0.2, 0.2]);
legend('Location', 'southeast', 'FontName', 'SimHei', 'FontSize', 11);
box on; gca.LineWidth = 1;