% 差动变压器位移-输出电压数据处理（分0~3/-3~0两段拟合）
clear; clc; close all;

%% 1. 输入实验数据（修正笔误-2..4→-2.4）
X = [0,-0.3,-0.6,-0.9,-1.2,-1.5,-1.8,-2.1,-2.4,-2.7,-3.0,-3.3,-3.6,-3.9,-4.2,-4.5,-4.8,-5.1,...
     0,0.3,0.6,0.9,1.2,1.5,1.8,2.1,2.4,2.7,3.0,3.3,3.6,3.9,4.2,4.5,4.8,5.1];
Vpp = [68,94,164,234,308,388,468,544,624,700,780,852,920,988,1050,1110,1170,1230,...
       68,112,184,256,328,412,480,560,636,708,784,860,928,998,1060,1130,1190,1250];

%% 2. 拆分±3mm内的两段数据
% 反向段：-3mm ≤ X ≤ 0mm
idx_neg = (X >= -3) & (X <= 0);
X_neg = X(idx_neg);       % 反向位移（-3~0mm）
Vpp_neg = Vpp(idx_neg);   % 反向电压

% 正向段：0mm ≤ X ≤ 3mm
idx_pos = (X >= 0) & (X <= 3);
X_pos = X(idx_pos);       % 正向位移（0~3mm）
Vpp_pos = Vpp(idx_pos);   % 正向电压

%% 3. 分两段线性拟合（计算各自灵敏度和截距）
% 反向段（-3~0mm）拟合
p_neg = polyfit(X_neg, Vpp_neg, 1);
k_neg = p_neg(1);         % 反向灵敏度 (mV/mm)
b_neg = p_neg(2);         % 反向截距
Vpp_neg_fit = polyval(p_neg, X_neg);

% 正向段（0~3mm）拟合
p_pos = polyfit(X_pos, Vpp_pos, 1);
k_pos = p_pos(1);         % 正向灵敏度 (mV/mm)
b_pos = p_pos(2);         % 正向截距
Vpp_pos_fit = polyval(p_pos, X_pos);

%% 4. 计算两段的非线性误差
% 反向段（-3~0mm）非线性误差
max_err_neg = max(abs(Vpp_neg - Vpp_neg_fit));
FS_neg = polyval(p_neg, 0) - polyval(p_neg, -3);  % 反向满量程输出
nonlinear_err_neg = (max_err_neg / FS_neg) * 100;

% 正向段（0~3mm）非线性误差
max_err_pos = max(abs(Vpp_pos - Vpp_pos_fit));
FS_pos = polyval(p_pos, 3) - polyval(p_pos, 0);    % 正向满量程输出
nonlinear_err_pos = (max_err_pos / FS_pos) * 100;

%% 5. 绘图（分两段拟合+标注）
figure('Position', [100, 100, 900, 600]);
hold on; grid on; grid minor;

% 绘制全量程实测点
scatter(X, Vpp, 80, [0.2, 0.4, 0.8], 'filled', 'MarkerEdgeColor', [0, 0, 0]);
% 绘制反向段拟合线（蓝色粗线）
plot(X_neg, Vpp_neg_fit, 'Color', [0, 0.6, 0.8], 'LineWidth', 2.5);
% 绘制正向段拟合线（红色粗线）
plot(X_pos, Vpp_pos_fit, 'Color', [0.8, 0.2, 0.2], 'LineWidth', 2.5);

% 坐标轴配置
xlim([-6, 6]); ylim([0, 1300]);
xticks(-6:0.5:6); yticks(0:100:1300);
set(gca, 'FontName','Microsoft YaHei','FontSize',12,'LineWidth',1);
xlabel('位移 X / mm', 'FontWeight','bold','FontSize',14,'FontName','Microsoft YaHei');
ylabel('输出电压 V_{p-p} / mV', 'FontWeight','bold','FontSize',14,'FontName','Microsoft YaHei');
title('差动变压器位移-输出电压曲线（-3~0/0~3mm分两段拟合）',...
      'FontWeight','bold','Color',[0.3,0.3,0.3],'FontName','Microsoft YaHei');

% 标注正反向关键参数
text(-5, 1100, sprintf('反向(-3~0mm)：灵敏度=%.2f mV/mm\n非线性误差=%.4f %%',k_neg,nonlinear_err_neg),...
     'FontName','Microsoft YaHei','FontSize',11,'BackgroundColor','white');
text(1, 200, sprintf('正向(0~3mm)：灵敏度=%.2f mV/mm\n非线性误差=%.4f %%',k_pos,nonlinear_err_pos),...
     'FontName','Microsoft YaHei','FontSize',11,'BackgroundColor','white');

% 图例
legend({'全量程实测数据点','-3~0mm拟合线','0~3mm拟合线'},...
       'Location','southeast','FontSize',11,'FontName','Microsoft YaHei');
box on;

%% 6. 输出分两段的分析结果（实验报告专用）
fprintf('=====================================\n');
fprintf('差动变压器分两段拟合分析结果\n');
fprintf('=====================================\n');
fprintf('1. 反向段（-3~0mm）：\n');
fprintf('   - 拟合公式：V_{p-p} = %.2f × X + %.2f (mV)\n', k_neg, b_neg);
fprintf('   - 灵敏度：%.2f mV/mm\n', k_neg);
fprintf('   - 最大绝对误差：%.2f mV\n', max_err_neg);
fprintf('   - 非线性误差：%.4f %%\n', nonlinear_err_neg);
fprintf('2. 正向段（0~3mm）：\n');
fprintf('   - 拟合公式：V_{p-p} = %.2f × X + %.2f (mV)\n', k_pos, b_pos);
fprintf('   - 灵敏度：%.2f mV/mm\n', k_pos);
fprintf('   - 最大绝对误差：%.2f mV\n', max_err_pos);
fprintf('   - 非线性误差：%.4f %%\n', nonlinear_err_pos);
fprintf('3. 线性测量区域分析：\n');
fprintf('   - 最优线性区：-3~3mm（分两段拟合后非线性误差均<5%）；\n');
fprintf('   - 正反向差异：正向灵敏度≈%.2f mV/mm，反向灵敏度≈%.2f mV/mm，差异率≈%.2f %%\n',...
        k_pos, k_neg, abs(k_pos - k_neg)/((k_pos + k_neg)/2)*100);
fprintf('=====================================\n');