% 跑7个Simulink模型并存图
folder = fileparts(mfilename('fullpath'));
labels = {{'阶跃响应','斜坡响应'}, {'PID 阶跃响应'}, {'x','dx/dt'}, ...
    {'sin(t)','c(t)'}, {'input','output'}, {'单位阶跃力','正弦力'}, {'x','y','z'}};
for k = 1:7
    model = sprintf('course_lab%d', k);
    load_system(fullfile(folder, [model '.slx']));
    result = sim(model);
    t = result.signals.Time;
    y = result.signals.Data;
    if k == 5
        output = result.output;
    end
    fig = figure('Position',[50 50 940 360]);
    if isprop(fig,'Theme')
        fig.Theme = 'light';
    end
    if k == 7
        fig.Position(4) = 640;
        tiledlayout(fig,2,2,'TileSpacing','compact','Padding','compact');
        data = [t y];
        % x-t、x-y、x-z、y-z
        pairs = [1 2; 2 3; 2 4; 3 4];
        names = {'t (s)','x','y','z'};
        for j = 1:4
            nexttile;
            a = pairs(j,1);
            b = pairs(j,2);
            plot(data(:,a),data(:,b),'LineWidth',1);
            xlabel(names{a}); ylabel(names{b}); grid on
        end
    elseif ismember(k,[1 6])
        tiledlayout(fig,1,2,'TileSpacing','compact','Padding','compact');
        for j = 1:2
            nexttile;
            plot(t,y(:,j),'LineWidth',1.5);
            title(labels{k}{j}); xlabel('t (s)'); grid on
            if k == 1
                hold on
                plot(t, (j == 1) + (j == 2)*t, '--');
                legend('输出','输入','Location','northwest');
                ylabel('C(t)');
            else
                ylabel('位移 (m)');
            end
        end
    else
        plot(t,y,'LineWidth',1.4);
        xlabel('t (s)'); grid on
        legend(labels{k},'Location','best');
    end
    exportgraphics(fig,fullfile(folder,[model '_response.png']),'Resolution',150);
    fprintf('Lab %d: final, minimum, maximum\n',k);
    disp([y(end,:); min(y); max(y)]);
    close(fig);
end
