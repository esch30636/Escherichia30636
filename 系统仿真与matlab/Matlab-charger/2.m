function [out1, out2, out3] = charger_app(action, varargin)
% 充电站排队与负荷管理仿真
% 不传参打开界面，命令行可传config、scenarios、simulate、study、peak、figures、verify
if nargin == 0
    action = "on";
end
key = lower(string(action));
switch key
    case {"on", "off"}
        win = build_app(key);
        if nargout > 0
            out1 = win;
        end
    case "config"
        out1 = charger_config();
    case "scenarios"
        [out1, out2] = charger_scenarios();
    case "simulate"
        out1 = simulate_charger(varargin{:});
    case "study"
        [out1, out2, out3] = run_charger_study(varargin{:});
    case "peak"
        out1 = run_peak_study(varargin{:});
    case "figures"
        export_charger_figures(varargin{:});
    case "verify"
        verify_charger();
    otherwise
        error('Charger:UnknownAction', '不支持的调用参数：%s', char(action));
end
end

function window = build_app(visibility)
arguments
    visibility (1, 1) string {mustBeMember(visibility, ["on", "off"])} = "on"
end

[scenarioNames, configs] = charger_scenarios();

window = figure('Name', '电动汽车充电站排队与负荷管理仿真', ...
    'NumberTitle', 'off', 'Visible', visibility, ...
    'Position', [80 60 1200 740], 'Units', 'pixels');

paramPanel = uipanel(window, 'Title', '参数设置', 'Units', 'pixels');
uicontrol(paramPanel, 'Style', 'text', 'String', '预设方案', ...
    'HorizontalAlignment', 'left', 'Units', 'pixels', 'Tag', 'PresetLabel');
preset = uicontrol(paramPanel, 'Style', 'popupmenu', ...
    'String', cellstr(scenarioNames), 'Value', 1, ...
    'Callback', @load_preset, 'Units', 'pixels', 'Tag', 'ScenarioPreset');

guns = add_field(paramPanel, '充电枪数');
gunPower = add_field(paramPanel, '单枪额定功率/kW');
siteLimit = add_field(paramPanel, '站级功率上限/kW');
battery = add_field(paramPanel, '电池容量/kWh');
rngSeed = add_field(paramPanel, '随机种子');

socInitLabel = uicontrol(paramPanel, 'Style', 'text', 'String', '初始SOC/%', ...
    'HorizontalAlignment', 'left', 'Units', 'pixels');
initial(1) = add_edit(paramPanel);
initial(2) = add_edit(paramPanel);
socTargetLabel = uicontrol(paramPanel, 'Style', 'text', 'String', '目标SOC/%', ...
    'HorizontalAlignment', 'left', 'Units', 'pixels');
target(1) = add_edit(paramPanel);
target(2) = add_edit(paramPanel);

paramLabels = [findobj(paramPanel, 'Tag', 'PresetLabel'), ...
    guns.label, gunPower.label, siteLimit.label, battery.label, rngSeed.label, ...
    socInitLabel, socTargetLabel];
paramControls = [preset, guns.edit, gunPower.edit, siteLimit.edit, battery.edit, rngSeed.edit];

ratePanel = uipanel(window, 'Title', '分时到达率：辆/h', 'Units', 'pixels');
arrivalRate = uitable(ratePanel, 'Units', 'pixels', ...
    'ColumnName', {'小时', '到达率', '小时', '到达率'}, ...
    'ColumnEditable', [false true false true], ...
    'ColumnFormat', {'numeric', 'bank', 'numeric', 'bank'}, ...
    'RowName', {}, 'CellEditCallback', @parameters_changed, ...
    'Tag', 'ArrivalRates');

actionPanel = uipanel(window, 'Title', '操作', 'Units', 'pixels');
runButton = uicontrol(actionPanel, 'Style', 'pushbutton', 'String', '运行仿真', ...
    'Callback', @run_simulation, 'Units', 'pixels', 'Tag', 'RunSimulation');
pinButton = uicontrol(actionPanel, 'Style', 'pushbutton', 'String', '设为基准', ...
    'Callback', @pin_baseline, 'Units', 'pixels', 'Tag', 'PinBaseline');
resetButton = uicontrol(actionPanel, 'Style', 'pushbutton', 'String', '重置', ...
    'Callback', @reset_app, 'Units', 'pixels', 'Tag', 'ResetApp');
exportButton = uicontrol(actionPanel, 'Style', 'pushbutton', 'String', '导出CSV', ...
    'Callback', @export_csv, 'Units', 'pixels', 'Tag', 'ExportResults');

summaryPanel = uipanel(window, 'Title', '结果统计', 'Units', 'pixels', ...
    'Tag', 'SummaryTitle');
metrics = uitable(summaryPanel, 'Units', 'pixels', ...
    'ColumnName', {'方案', 'P95等待/min', '24h完成', '平均等待/min', ...
    '到达数', '利用率/%', '峰值并发', '峰值功率/kW', '24h排队'}, ...
    'RowName', {}, 'Tag', 'MetricsTable');

playbackPanel = uipanel(window, 'Title', '过程回放', 'Units', 'pixels');
play = uicontrol(playbackPanel, 'Style', 'pushbutton', 'String', '回放', ...
    'Callback', @toggle_play, 'Units', 'pixels', 'Tag', 'Play');
stopBtn = uicontrol(playbackPanel, 'Style', 'pushbutton', 'String', '停止', ...
    'Callback', @(~,~) scrub(0), 'Units', 'pixels', 'Tag', 'Stop');
previous = uicontrol(playbackPanel, 'Style', 'pushbutton', 'String', '上一事件', ...
    'Callback', @(~,~) jump_to('previous'), 'Units', 'pixels', 'Tag', 'PrevEvent');
following = uicontrol(playbackPanel, 'Style', 'pushbutton', 'String', '下一事件', ...
    'Callback', @(~,~) jump_to('next'), 'Units', 'pixels', 'Tag', 'NextEvent');
peak = uicontrol(playbackPanel, 'Style', 'pushbutton', 'String', '排队峰值', ...
    'Callback', @(~,~) jump_to('peak'), 'Units', 'pixels', 'Tag', 'PeakQueue');
closeBtn = uicontrol(playbackPanel, 'Style', 'pushbutton', 'String', '闭站时刻', ...
    'Callback', @(~,~) jump_to('close'), 'Units', 'pixels', 'Tag', 'CloseTime');
seek = uicontrol(playbackPanel, 'Style', 'slider', 'Min', 0, 'Max', 24, ...
    'Value', 24, 'SliderStep', [0.01 0.1], 'Callback', @(s,~) scrub(s.Value), ...
    'Units', 'pixels', 'Tag', 'Hour');
addlistener(seek, 'ContinuousValueChange', @(s,~) scrub(s.Value));
snapshot = uitable(playbackPanel, 'Units', 'pixels', ...
    'ColumnName', {'方案', '时刻', '排队', '在充', '总功率/kW', '单枪/kW', '累计供电/kWh', '进度/%'}, ...
    'RowName', {}, 'Tag', 'Snapshot');

queueAxis = make_axis('排队车辆数', '车辆数/辆', 'QueueChart');
chargeAxis = make_axis('在充车辆数', '车辆数/辆', 'ConcurrentChart');
powerAxis = make_axis('站级功率', '功率/kW', 'PowerChart');
waitAxis = make_axis('等待时间分布', '车辆数/辆', 'WaitHistogram');

status = uicontrol(window, 'Style', 'text', 'String', '', ...
    'HorizontalAlignment', 'left', 'Units', 'pixels', 'Tag', 'RunStatus');

latest = [];
baseline = [];
pending = false;
markers = gobjects(1, 3);
delivered = [];
baselineDelivered = [];
player = timer('ExecutionMode', 'fixedRate', 'Period', 0.15, 'TimerFcn', @advance);
window.DeleteFcn = @dispose;
window.SizeChangedFcn = @resize_ui;

resize_ui();
reset_app();

    function item = add_field(parent, text)
        item.label = uicontrol(parent, 'Style', 'text', 'String', text, ...
            'HorizontalAlignment', 'left', 'Units', 'pixels');
        item.edit = add_edit(parent);
    end

    function control = add_edit(parent)
        control = uicontrol(parent, 'Style', 'edit', 'String', '', ...
            'HorizontalAlignment', 'right', 'Units', 'pixels', ...
            'Callback', @parameters_changed);
    end

    function ax = make_axis(heading, unit, tag)
        ax = axes(window, 'Units', 'pixels', 'Tag', tag, 'Box', 'on');
        if isprop(ax, 'Toolbar') && ~isempty(ax.Toolbar)
            ax.Toolbar.Visible = 'off';
        end
        title(ax, heading);
        ylabel(ax, unit);
        grid(ax, 'on');
    end

    function resize_ui(~, ~)
        if ~ishandle(window)
            return
        end
        pos = window.Position;
        w = max(920, pos(3));
        h = max(620, pos(4));
        m = 10;
        gap = 8;
        statusH = 22;
        leftW = 310;
        rightX = m + leftW + gap;
        rightW = w - rightX - m;
        topY = h - m;
        bottomY = m + statusH + 4;

        paramH = 248;
        actionH = 88;
        rateH = max(220, topY - bottomY - paramH - actionH - 2 * gap);
        paramPanel.Position = [m, topY - paramH, leftW, paramH];
        ratePanel.Position = [m, bottomY + actionH + gap, leftW, rateH];
        actionPanel.Position = [m, bottomY, leftW, actionH];

        innerW = leftW - 16;
        labelW = 128;
        editX = 8 + labelW + 6;
        editW = innerW - labelW - 6;
        rowH = 22;
        rowStep = 27;
        y = paramH - 42;
        for i = 1:6
            paramLabels(i).Position = [8, y - 2, labelW, rowH];
            paramControls(i).Position = [editX, y, editW, rowH];
            y = y - rowStep;
        end
        halfW = floor((editW - 6) / 2);
        paramLabels(7).Position = [8, y - 2, labelW, rowH];
        initial(1).Position = [editX, y, halfW, rowH];
        initial(2).Position = [editX + halfW + 6, y, editW - halfW - 6, rowH];
        y = y - rowStep;
        paramLabels(8).Position = [8, y - 2, labelW, rowH];
        target(1).Position = [editX, y, halfW, rowH];
        target(2).Position = [editX + halfW + 6, y, editW - halfW - 6, rowH];

        rateTableW = leftW - 14;
        arrivalRate.Position = [6, 6, rateTableW, rateH - 26];
        hourCol = 42;
        valCol = floor((rateTableW - 2 * hourCol - 4) / 2);
        arrivalRate.ColumnWidth = {hourCol, valCol, hourCol, valCol};

        btnW = floor((innerW - 8) / 2);
        btnH = 28;
        runButton.Position = [8, 40, btnW, btnH];
        pinButton.Position = [8 + btnW + 8, 40, innerW - btnW - 8, btnH];
        resetButton.Position = [8, 8, btnW, btnH];
        exportButton.Position = [8 + btnW + 8, 8, innerW - btnW - 8, btnH];

        summaryH = 96;
        playbackH = 142;
        summaryPanel.Position = [rightX, topY - summaryH, rightW, summaryH];
        playbackPanel.Position = [rightX, topY - summaryH - gap - playbackH, rightW, playbackH];

        mTableW = rightW - 14;
        metrics.Position = [6, 6, mTableW, summaryH - 26];
        firstCol = 108;
        otherCol = floor((mTableW - firstCol - 4) / 8);
        metrics.ColumnWidth = [{firstCol}, repmat({otherCol}, 1, 8)];

        buttons = [play, stopBtn, previous, following, peak, closeBtn];
        widths = [64, 64, 74, 74, 74, 74];
        bx = 8;
        for i = 1:numel(buttons)
            buttons(i).Position = [bx, playbackH - 44, widths(i), 24];
            bx = bx + widths(i) + 6;
        end
        seek.Position = [8, playbackH - 68, rightW - 16, 18];
        snapshot.Position = [6, 6, mTableW, playbackH - 80];
        snapCol1 = 108;
        snapRest = floor((mTableW - snapCol1 - 4) / 7);
        snapshot.ColumnWidth = [{snapCol1}, repmat({snapRest}, 1, 7)];

        % 直接设Position，避免OuterPosition留白过大
        plotTop = topY - summaryH - gap - playbackH - gap;
        plotAreaH = plotTop - bottomY;
        plotW = floor((rightW - gap) / 2);
        plotH = floor((plotAreaH - gap) / 2);
        padL = 54;
        padR = 14;
        padB = 42;
        padT = 26;
        axisW1 = max(120, plotW - padL - padR);
        axisW2 = max(120, rightW - plotW - gap - padL - padR);
        axisH = max(90, plotH - padB - padT);
        queueAxis.Position = [rightX + padL, bottomY + plotH + gap + padB, axisW1, axisH];
        chargeAxis.Position = [rightX + plotW + gap + padL, bottomY + plotH + gap + padB, axisW2, axisH];
        powerAxis.Position = [rightX + padL, bottomY + padB, axisW1, axisH];
        waitAxis.Position = [rightX + plotW + gap + padL, bottomY + padB, axisW2, axisH];

        status.Position = [m, m, w - 2 * m, statusH];
    end

    function dispose(~, ~)
        stop(player);
        delete(player);
    end

    function reset_app(~, ~)
        baseline = [];
        baselineDelivered = [];
        preset.Value = 1;
        load_preset();
        run_simulation();
    end

    function pause_play()
        stop(player);
        play.String = '继续';
    end

    function parameters_changed(~, ~)
        pending = true;
        status.String = '参数已修改，请重新运行仿真';
    end

    function toggle_play(~, ~)
        if strcmp(player.Running, 'on')
            pause_play();
            return
        end
        if seek.Value >= seek.Max
            show_hour(0);
        end
        play.String = '暂停';
        start(player);
    end

    function advance(~, ~)
        if ~ishandle(window)
            return
        end
        finish = latest.Timeline.Hour(end);
        if finish <= 0
            stop(player);
            return
        end
        show_hour(min(finish, seek.Value + finish / 200));
    end

    function scrub(hour)
        pause_play();
        if isempty(latest)
            return
        end
        show_hour(min(latest.Timeline.Hour(end), max(0, hour)));
    end

    function jump_to(destination)
        pause_play();
        trace = latest.Timeline;
        switch destination
            case 'previous'
                index = find(trace.Hour < seek.Value, 1, 'last');
            case 'next'
                index = find(trace.Hour > seek.Value, 1);
            case 'peak'
                index = find(trace.QueueCount == latest.Metrics.PeakQueue, 1);
            case 'close'
                index = find(trace.Hour == 24, 1);
        end
        if ~isempty(index)
            show_hour(trace.Hour(index), true);
        end
    end

    function show_hour(hour, inspectEvent)
        trace = latest.Timeline;
        finish = trace.Hour(end);
        if finish > 0
            seek.Value = min(finish, max(0, hour));
        end
        set(markers, 'Value', hour);
        previous.Enable = on_off(hour > 0);
        following.Enable = on_off(hour < finish);
        if hour == 0 || hour >= finish
            stop(player);
            play.String = '回放';
        end

        % 相邻事件之间功率不变，补上当前区间电量
        clockText = format_clock(hour);
        rows = snapshot_row(label_for('当前', latest.Config), latest, delivered, hour, clockText);
        if ~isempty(baseline)
            rows = [rows; snapshot_row(label_for('基准', baseline.Config), baseline, baselineDelivered, hour, clockText)];
        end
        snapshot.Data = rows;

        if ~pending
            if nargin > 1 && inspectEvent && hour > 0
                status.String = sprintf('%s，%s', clockText, event_text(latest.Vehicles, hour));
            else
                status.String = '就绪';
            end
        end
    end

    function load_preset(~, ~)
        config = configs(preset.Value);
        guns.edit.String = sprintf('%d', config.GunCount);
        gunPower.edit.String = sprintf('%g', config.GunPowerKW);
        siteLimit.edit.String = sprintf('%g', config.SiteLimitKW);
        battery.edit.String = sprintf('%g', config.BatteryKWh);
        rngSeed.edit.String = sprintf('%.0f', config.Seed);
        initial(1).String = sprintf('%g', 100 * config.InitialSOCRange(1));
        initial(2).String = sprintf('%g', 100 * config.InitialSOCRange(2));
        target(1).String = sprintf('%g', 100 * config.TargetSOCRange(1));
        target(2).String = sprintf('%g', 100 * config.TargetSOCRange(2));
        rates = config.HourlyArrivalRate(:);
        arrivalRate.Data = [(0:11)', rates(1:12), (12:23)', rates(13:24)];
        parameters_changed();
    end

    function run_simulation(~, ~)
        gunCount = str2double(guns.edit.String);
        pGun = str2double(gunPower.edit.String);
        pSite = str2double(siteLimit.edit.String);
        cap = str2double(battery.edit.String);
        seedVal = str2double(rngSeed.edit.String);
        sInit = [str2double(initial(1).String), str2double(initial(2).String)] / 100;
        sTarget = [str2double(target(1).String), str2double(target(2).String)] / 100;
        rates = [arrivalRate.Data(:, 2); arrivalRate.Data(:, 4)]';

        if ~is_pos_int(gunCount) || gunCount > 1000
            errordlg('充电枪数须为1到1000的整数', '参数错误');
            return
        end
        if any(~isfinite([pGun pSite cap]) | [pGun pSite cap] <= 0)
            errordlg('功率和电池容量须为正数', '参数错误');
            return
        end
        if ~isfinite(seedVal) || seedVal < 0 || seedVal > 2^32 - 1 || seedVal ~= floor(seedVal)
            errordlg('随机种子须为非负整数', '参数错误');
            return
        end
        if any(~isfinite([sInit sTarget]) | [sInit sTarget] < 0 | [sInit sTarget] > 1) ...
                || ~issorted(sInit) || ~issorted(sTarget)
            errordlg('SOC须在0到100之间且下限不高于上限', '参数错误');
            return
        end
        if any(~isfinite(rates) | rates < 0)
            errordlg('到达率须为非负有限数', '参数错误');
            return
        end

        config = struct('GunCount', gunCount, 'GunPowerKW', pGun, ...
            'SiteLimitKW', pSite, 'BatteryKWh', cap, ...
            'InitialSOCRange', sInit, 'TargetSOCRange', sTarget, ...
            'HourlyArrivalRate', rates, 'Seed', seedVal);

        stop(player);
        latest = simulate_charger(config);
        pending = false;
        trace = latest.Timeline;
        delivered = [0; cumsum(diff(trace.Hour) .* trace.PowerKW(1:end - 1))];
        finish = trace.Hour(end);
        if finish > 0
            seek.Enable = 'on';
            seek.Max = finish;
            seek.Value = finish;
        else
            seek.Enable = 'off';
            seek.Max = 1;
            seek.Value = 0;
        end
        show_result();
    end

    function pin_baseline(~, ~)
        baseline = latest;
        baselineDelivered = delivered;
        show_result();
    end

    function show_result()
        current = latest.Metrics;
        summaryPanel.Title = '结果统计';

        legend(queueAxis, 'off');
        axesList = [queueAxis, chargeAxis, powerAxis];
        signals = {'QueueCount', 'ChargingCount', 'PowerKW'};
        titles = {'排队车辆数', '在充车辆数', '站级功率'};
        yLabels = {'车辆数/辆', '车辆数/辆', '功率/kW'};
        for k = 1:3
            draw_signal(axesList(k), signals{k}, titles{k}, yLabels{k});
            markers(k) = xline(axesList(k), latest.Timeline.Hour(end), 'k-', ...
                'HandleVisibility', 'off');
        end

        peak.Enable = on_off(current.PeakQueue > 0);
        show_hour(seek.Value);

        metrics.Data = metric_row(label_for('当前', latest.Config), current);
        if ~isempty(baseline)
            metrics.Data = [metrics.Data; metric_row(label_for('基准', baseline.Config), baseline.Metrics)];
            legend(queueAxis, 'show', 'Location', 'northwest');
        end

        legend(waitAxis, 'off');
        cla(waitAxis);
        hold(waitAxis, 'on');
        waits = latest.Vehicles.WaitMinutes;
        reference = [];
        if ~isempty(baseline)
            reference = baseline.Vehicles.WaitMinutes;
        end
        longest = max([0; waits; reference], [], 'omitnan');
        width = 10 * max(1, ceil(longest / 600));
        edges = 0:width:(longest + width);
        histogram(waitAxis, waits, edges, 'DisplayName', '当前');
        if ~isempty(baseline)
            histogram(waitAxis, reference, edges, 'DisplayStyle', 'stairs', ...
                'LineStyle', '--', 'DisplayName', '基准');
            legend(waitAxis, 'show', 'Location', 'northeast');
        end
        title(waitAxis, '等待时间分布');
        xlabel(waitAxis, '等待时间/min');
        ylabel(waitAxis, '车辆数/辆');
        grid(waitAxis, 'on');
        box(waitAxis, 'on');
        hold(waitAxis, 'off');
    end

    function draw_signal(ax, variable, heading, yText)
        delete(findall(ax, 'Type', 'constantline'));
        cla(ax);
        time = latest.Timeline.Hour;
        hold(ax, 'on');
        stairs(ax, time, latest.Timeline.(variable), 'DisplayName', '当前');
        last = time(end);
        if ~isempty(baseline)
            reference = baseline.Timeline;
            stairs(ax, reference.Hour, reference.(variable), '--', 'DisplayName', '基准');
            last = max(last, reference.Hour(end));
        end
        xline(ax, 24, ':', 'HandleVisibility', 'off');
        xlim(ax, [0, max(25, last)]);
        title(ax, heading);
        xlabel(ax, '时间/h');
        ylabel(ax, yText);
        grid(ax, 'on');
        box(ax, 'on');
        hold(ax, 'off');
    end

    function export_csv(~, ~)
        destination = uigetdir(pwd, '选择结果导出文件夹');
        if isequal(destination, 0)
            return
        end
        writetable(latest.Timeline, fullfile(destination, 'charger_timeline.csv'));
        writetable(latest.Vehicles, fullfile(destination, 'charger_vehicles.csv'));
        writetable(struct2table(latest.Metrics), fullfile(destination, 'charger_metrics.csv'));
        configuration = rmfield(latest.Config, 'HourlyArrivalRate');
        hourlyRates = table((0:23)', latest.Config.HourlyArrivalRate(:), ...
            'VariableNames', {'Hour', 'ArrivalRate'});
        writetable(struct2table(configuration, 'AsArray', true), fullfile(destination, 'charger_config.csv'));
        writetable(hourlyRates, fullfile(destination, 'charger_arrival_rates.csv'));
        status.String = ['已导出至：' destination];
    end
end

function description = event_text(vehicles, hour)
parts = strings(0, 1);
if hour == 24
    parts(end + 1) = "闭站";
end
times = {vehicles.FinishHour, vehicles.ArrivalHour, vehicles.StartHour};
actions = ["充完", "到站", "开充"];
for i = 1:3
    ids = find(times{i} == hour);
    if ~isempty(ids)
        parts(end + 1) = strjoin(string(ids), "、") + "号车" + actions(i);
        if i == 3 && isscalar(ids)
            parts(end) = parts(end) + sprintf('，等待%.1fmin', vehicles.WaitMinutes(ids));
        end
    end
end
description = strjoin(parts, "，");
end

function row = metric_row(label, data)
row = {label, sprintf('%.1f', data.P95WaitMinutes), sprintf('%d', data.CompletedByClose), ...
    sprintf('%.1f', data.MeanWaitMinutes), sprintf('%d', data.Arrivals), ...
    sprintf('%.1f', data.UtilizationPct), sprintf('%d', data.PeakConcurrent), ...
    sprintf('%.1f', data.PeakPowerKW), sprintf('%d', data.QueueAtClose)};
if data.NeedsCharge == 0
    row([2 4]) = {'—', '—'};
end
end

function text = label_for(prefix, config)
text = sprintf('%s%d枪，%gkW', prefix, config.GunCount, config.SiteLimitKW);
end

function clockText = format_clock(hour)
seconds = floor(3600 * hour);
clockText = sprintf('%02d:%02d:%02d', mod(floor(seconds / 3600), 24), ...
    mod(floor(seconds / 60), 60), mod(seconds, 60));
if hour >= 24
    clockText = sprintf('第%d天，%s', floor(hour / 24) + 1, clockText);
end
end

function row = snapshot_row(label, simResult, cumEnergy, hour, clockText)
trace = simResult.Timeline;
idx = find(trace.Hour <= hour, 1, 'last');
energy = cumEnergy(idx) + trace.PowerKW(idx) * (hour - trace.Hour(idx));
total = cumEnergy(end);
ratio = 0;
if total > 0
    ratio = min(1, energy / total);
end
count = trace.ChargingCount(idx);
power = trace.PowerKW(idx);
row = {label, clockText, sprintf('%d', trace.QueueCount(idx)), ...
    sprintf('%d/%d', count, simResult.Config.GunCount), ...
    sprintf('%.1f', power), sprintf('%.1f', power / max(1, count)), ...
    sprintf('%.1f', energy), sprintf('%.1f', 100 * ratio)};
end

function state = on_off(flag)
if flag
    state = 'on';
else
    state = 'off';
end
end

function ok = is_pos_int(x)
ok = isscalar(x) && isfinite(x) && x >= 1 && x == floor(x);
end

function config = charger_config()
config.GunCount = 6;
config.GunPowerKW = 60;
config.SiteLimitKW = 240;
config.BatteryKWh = 70;
config.InitialSOCRange = [0.15, 0.55];
config.TargetSOCRange = [0.85, 0.85];
% 24小时到达率，下标1对应0:00至1:00，单位辆/h
config.HourlyArrivalRate = [1 1 0.5 0.5 0.5 1 2 4 6 5 4 4 ...
    5 5 5 6 7 10 13 13 10 7 4 2];
config.Seed = 2026;
end

function [names, configs] = charger_scenarios()
% 基准、加枪、增容、双改
names = ["基准"; "增加充电枪"; "提高站级上限"; "两项同时调整"];
configs = repmat(charger_config(), 4, 1);
configs(2).GunCount = 8;
configs(3).SiteLimitKW = 360;
configs(4).GunCount = 8;
configs(4).SiteLimitKW = 360;
end

function result = simulate_charger(config, arrivals, outputMode)
% outputMode支持full、raw、metrics
dayEnd = 24;
if nargin < 3
    outputMode = "full";
end
isMetricsOnly = strcmp(outputMode, 'metrics');
isFull = strcmp(outputMode, 'full');

validate_config_fast(config, dayEnd);

if nargin < 2 || isempty(arrivals)
    [arrivalHour, s0, s1] = generate_arrivals_fast(config);
else
    if istable(arrivals)
        arrivalHour = double(arrivals.ArrivalHour);
        s0 = double(arrivals.InitialSOC);
        s1 = double(arrivals.TargetSOC);
    else
        arrivalHour = double(arrivals(:, 1));
        s0 = double(arrivals(:, 2));
        s1 = double(arrivals(:, 3));
    end
    nIn = numel(arrivalHour);
    if ~iscolumn(arrivalHour) || numel(s0) ~= nIn || numel(s1) ~= nIn
        error('Charger:InvalidArrivals', '到达表列长度不一致');
    end
    if any(~isfinite(arrivalHour) | arrivalHour < 0 | arrivalHour >= dayEnd) || ~isreal(arrivalHour)
        error('Charger:InvalidArrivalHour', 'ArrivalHour 须在 [0, 24) 内且为有限实数');
    end
    if any(~isfinite(s0) | s0 < 0 | s0 > 1) || ~isreal(s0) || ...
            any(~isfinite(s1) | s1 < 0 | s1 > 1) || ~isreal(s1)
        error('Charger:InvalidSOC', 'SOC 须在 [0, 1] 内且为有限实数');
    end
    if ~issorted(arrivalHour)
        [arrivalHour, ord] = sort(arrivalHour);
        s0 = s0(ord);
        s1 = s1(ord);
    end
end

gunCount = config.GunCount;
gunPower = config.GunPowerKW;
siteLimit = config.SiteLimitKW;
nAll = numel(arrivalHour);
demandAll = config.BatteryKWh * max(0, s1 - s0);

% 全都需充电时不另做拷贝
allNeed = true;
if config.InitialSOCRange(2) > config.TargetSOCRange(1) || (nargin >= 2 && ~isempty(arrivals))
    for i = 1:nAll
        if demandAll(i) <= 0
            allNeed = false;
            break
        end
    end
end
if allNeed
    arrJ = arrivalHour;
    remJ = demandAll;
    nJobs = nAll;
else
    needs = demandAll > 0;
    arrJ = arrivalHour(needs);
    remJ = demandAll(needs);
    nJobs = numel(arrJ);
end

arrClock = [arrJ; Inf];
if isMetricsOnly
    waitJ = NaN(nJobs, 1);
    doneClose = 0;
    trace = [];
else
    startJ = NaN(nJobs, 1);
    finishJ = NaN(nJobs, 1);
    trace = zeros(2 * nJobs + 2, 4);
    tRows = 1;
end

% 按枪数预留数组，不在循环里增删
slotCap = max(1, min(gunCount, nJobs));
actId = zeros(1, slotCap);
actRem = zeros(1, slotCap);
actCount = 0;

nextArr = 1;
nextStart = 1;
clock = 0;
closing = dayEnd;
energyTolerance = 1e-10;

peakQ = 0;
peakC = 0;
peakP = 0;
utilSum = 0;
qSum = 0;
eSum = 0;
qClose = 0;
curQ = 0;
curP = 0;

while nextArr <= nJobs || actCount > 0 || closing < Inf
    totalP = actCount * gunPower;
    if totalP > siteLimit
        totalP = siteLimit;
    end
    if actCount > 0
        perGun = totalP / actCount;
        minRem = actRem(1);
        for k = 2:actCount
            if actRem(k) < minRem
                minRem = actRem(k);
            end
        end
        nextFin = clock + minRem / perGun;
    else
        perGun = 0;
        nextFin = Inf;
    end

    % 跳到最近的到站、充完或闭站时刻
    nextEv = arrClock(nextArr);
    if nextFin < nextEv
        nextEv = nextFin;
    end
    if closing < nextEv
        nextEv = closing;
    end

    % 只积前24小时，闭站后继续把队清空
    cp = clock;
    if cp > dayEnd
        cp = dayEnd;
    end
    cn = nextEv;
    if cn > dayEnd
        cn = dayEnd;
    end
    dt = cn - cp;
    if dt > 0
        qSum = qSum + dt * curQ;
        utilSum = utilSum + dt * actCount;
        eSum = eSum + dt * curP;
    end

    % 先按上一段功率扣减剩余电量
    if actCount > 0
        spent = perGun * (nextEv - clock);
        writePos = 0;
        for k = 1:actCount
            rLeft = actRem(k) - spent;
            if rLeft <= energyTolerance
                if isMetricsOnly
                    if nextEv <= dayEnd
                        doneClose = doneClose + 1;
                    end
                else
                    finishJ(actId(k)) = nextEv;
                end
            else
                writePos = writePos + 1;
                actId(writePos) = actId(k);
                actRem(writePos) = rLeft;
            end
        end
        actCount = writePos;
    end

    clock = nextEv;
    while arrClock(nextArr) <= clock
        nextArr = nextArr + 1;
    end
    if clock == closing
        closing = Inf;
    end

    % 先释放枪位，再按到站顺序接枪
    startCnt = gunCount - actCount;
    waiting = nextArr - nextStart;
    if waiting < startCnt
        startCnt = waiting;
    end
    for k = 1:startCnt
        job = nextStart + k - 1;
        if isMetricsOnly
            waitJ(job) = (clock - arrJ(job)) * 60;
        else
            startJ(job) = clock;
        end
        actCount = actCount + 1;
        actId(actCount) = job;
        actRem(actCount) = remJ(job);
    end
    nextStart = nextStart + startCnt;

    curQ = nextArr - nextStart;
    curP = actCount * gunPower;
    if curP > siteLimit
        curP = siteLimit;
    end
    if clock < dayEnd
        if curQ > peakQ
            peakQ = curQ;
        end
        if actCount > peakC
            peakC = actCount;
        end
        if curP > peakP
            peakP = curP;
        end
    elseif clock == dayEnd
        qClose = curQ;
    end

    if ~isMetricsOnly
        tRows = tRows + 1;
        trace(tRows, 1) = clock;
        trace(tRows, 2) = curQ;
        trace(tRows, 3) = actCount;
        trace(tRows, 4) = curP;
    end
end

if nJobs > 0
    if ~isMetricsOnly
        waitJ = (startJ - arrJ) * 60;
        doneClose = 0;
        for i = 1:nJobs
            if finishJ(i) <= dayEnd
                doneClose = doneClose + 1;
            end
        end
    end
    sWait = sort(waitJ);
    p95 = sWait(ceil(0.95 * nJobs));
    meanW = sum(waitJ) / nJobs;
else
    waitJ = zeros(0, 1);
    p95 = NaN;
    meanW = NaN;
    doneClose = 0;
end

metricsVec = [nAll, nJobs, nAll - nJobs, meanW, p95, ...
    100 * utilSum / (dayEnd * gunCount), qSum / dayEnd, ...
    peakQ, peakC, peakP, doneClose, qClose, eSum, (clock - dayEnd) * 60];

if isMetricsOnly
    result.Metrics = metricsVec;
    result.Arrivals = [arrivalHour, s0, s1];
    return
end

trace = trace(1:tRows, :);
if allNeed
    startAll = startJ;
    finishAll = finishJ;
    waitAll = waitJ;
else
    startAll = NaN(nAll, 1);
    finishAll = NaN(nAll, 1);
    waitAll = NaN(nAll, 1);
    startAll(needs) = startJ;
    finishAll(needs) = finishJ;
    waitAll(needs) = waitJ;
end

metrics = struct( ...
    'Arrivals', metricsVec(1), ...
    'NeedsCharge', metricsVec(2), ...
    'NoChargeNeeded', metricsVec(3), ...
    'MeanWaitMinutes', metricsVec(4), ...
    'P95WaitMinutes', metricsVec(5), ...
    'UtilizationPct', metricsVec(6), ...
    'MeanQueue', metricsVec(7), ...
    'PeakQueue', metricsVec(8), ...
    'PeakConcurrent', metricsVec(9), ...
    'PeakPowerKW', metricsVec(10), ...
    'CompletedByClose', metricsVec(11), ...
    'QueueAtClose', metricsVec(12), ...
    'EnergyByCloseKWh', metricsVec(13), ...
    'DrainMinutes', metricsVec(14));

if isFull
    result.Timeline = table(trace(:, 1), trace(:, 2), trace(:, 3), trace(:, 4), ...
        'VariableNames', {'Hour', 'QueueCount', 'ChargingCount', 'PowerKW'});
    result.Vehicles = table(arrivalHour, s0, s1, demandAll, startAll, finishAll, waitAll, ...
        'VariableNames', {'ArrivalHour', 'InitialSOC', 'TargetSOC', 'DemandKWh', ...
        'StartHour', 'FinishHour', 'WaitMinutes'});
else
    result.Timeline = trace;
    result.Vehicles = [arrivalHour, s0, s1, demandAll, startAll, finishAll, waitAll];
end
result.Config = config;
result.Metrics = metrics;
end

function validate_config_fast(config, dayEnd)
g = config.GunCount;
if ~(isscalar(g) && isnumeric(g) && isreal(g) && isfinite(g) && g >= 1 && g == floor(g))
    error('Charger:InvalidGunCount', 'GunCount 须为正整数');
end
pGun = config.GunPowerKW;
pSite = config.SiteLimitKW;
batt = config.BatteryKWh;
if ~(isscalar(pGun) && isnumeric(pGun) && isreal(pGun) && isfinite(pGun) && pGun > 0 && ...
        isscalar(pSite) && isnumeric(pSite) && isreal(pSite) && isfinite(pSite) && pSite > 0 && ...
        isscalar(batt) && isnumeric(batt) && isreal(batt) && isfinite(batt) && batt > 0)
    error('Charger:InvalidPowerOrBattery', '功率和电池容量须为正有限实数');
end
rates = config.HourlyArrivalRate;
if ~(isnumeric(rates) && isvector(rates) && numel(rates) == dayEnd && ...
        isreal(rates) && all(isfinite(rates) & rates >= 0))
    error('Charger:InvalidArrivalRate', 'HourlyArrivalRate 须为 24 维非负有限向量');
end
seed = config.Seed;
if ~(isscalar(seed) && isnumeric(seed) && isreal(seed) && isfinite(seed) && ...
        seed >= 0 && seed <= 2^32 - 1 && seed == floor(seed))
    error('Charger:InvalidSeed', 'Seed 须为 [0, 2^32-1] 内的整数');
end
r0 = config.InitialSOCRange;
r1 = config.TargetSOCRange;
if ~(isnumeric(r0) && numel(r0) == 2 && isreal(r0) && all(isfinite(r0) & r0 >= 0 & r0 <= 1)) || ...
        r0(1) > r0(2)
    error('Charger:InvalidSOCRange', 'InitialSOCRange 下限高于上限或越界');
end
if ~(isnumeric(r1) && numel(r1) == 2 && isreal(r1) && all(isfinite(r1) & r1 >= 0 & r1 <= 1)) || ...
        r1(1) > r1(2)
    error('Charger:InvalidSOCRange', 'TargetSOCRange 下限高于上限或越界');
end
end

function [arrivalHour, s0, s1] = generate_arrivals_fast(config)
% 一次预抽随机数，顺序和逐次rand一致
persistent stream
if isempty(stream)
    stream = RandStream('mt19937ar', 'Seed', config.Seed);
else
    reset(stream, config.Seed);
end

rates = config.HourlyArrivalRate;
totalRate = 0;
for h = 1:24
    totalRate = totalRate + rates(h);
end
bufLen = max(256, ceil(3 * totalRate + 128));
uBuf = rand(stream, bufLen, 1);
pos = 0;
cap = ceil(totalRate + 64);
arrivalHour = zeros(cap, 1);
n = 0;
for h = 1:24
    rate = rates(h);
    if rate > 0
        pos = pos + 1;
        if pos > bufLen
            uBuf = [uBuf; rand(stream, bufLen, 1)];
            bufLen = numel(uBuf);
        end
        withinHour = -log(uBuf(pos)) / rate;
        h0 = h - 1;
        while withinHour < 1
            n = n + 1;
            if n > cap
                cap = cap * 2;
                arrivalHour(cap, 1) = 0;
            end
            arrivalHour(n) = h0 + withinHour;
            pos = pos + 1;
            if pos > bufLen
                uBuf = [uBuf; rand(stream, bufLen, 1)];
                bufLen = numel(uBuf);
            end
            withinHour = withinHour - log(uBuf(pos)) / rate;
        end
    end
end
arrivalHour = arrivalHour(1:n);
needEnd = pos + 2 * n;
if needEnd > bufLen
    uBuf = [uBuf; rand(stream, needEnd - bufLen, 1)];
end
s0r = config.InitialSOCRange;
s1r = config.TargetSOCRange;
s0 = s0r(1) + (s0r(2) - s0r(1)) * uBuf(pos + 1 : pos + n);
s1 = s1r(1) + (s1r(2) - s1r(1)) * uBuf(pos + n + 1 : needEnd);
end

function [summary, runs, differences] = run_charger_study(outputDir, seeds)
arguments
    outputDir (1, 1) string = fullfile(fileparts(mfilename('fullpath')), 'results')
    seeds (1, :) double {mustBeInteger, mustBeNonnegative} = 2026:2065
end
[names, configs] = charger_scenarios();
scenarioCount = numel(names);
replications = numel(seeds);
assert(replications >= 2 && numel(unique(seeds)) == replications, ...
    '请至少提供两个不同的随机种子。');

metricNames = {'Arrivals', 'NeedsCharge', 'NoChargeNeeded', ...
    'MeanWaitMinutes', 'P95WaitMinutes', 'UtilizationPct', 'MeanQueue', ...
    'PeakQueue', 'PeakConcurrent', 'PeakPowerKW', 'CompletedByClose', ...
    'QueueAtClose', 'EnergyByCloseKWh', 'DrainMinutes'};
metricCount = numel(metricNames);
guns = [configs.GunCount]';
limits = [configs.SiteLimitKW]';

% 批处理跳过建table，只留首日基准轨迹写CSV
metricData = zeros(replications, scenarioCount, metricCount);
for day = 1:replications
    config = configs(1);
    config.Seed = seeds(day);
    if day == 1
        base = simulate_charger(config, [], 'raw');
        demand = base.Vehicles(:, 1:3);
        metricData(1, 1, :) = [base.Metrics.Arrivals, base.Metrics.NeedsCharge, ...
            base.Metrics.NoChargeNeeded, base.Metrics.MeanWaitMinutes, ...
            base.Metrics.P95WaitMinutes, base.Metrics.UtilizationPct, ...
            base.Metrics.MeanQueue, base.Metrics.PeakQueue, ...
            base.Metrics.PeakConcurrent, base.Metrics.PeakPowerKW, ...
            base.Metrics.CompletedByClose, base.Metrics.QueueAtClose, ...
            base.Metrics.EnergyByCloseKWh, base.Metrics.DrainMinutes];
    else
        res = simulate_charger(config, [], 'metrics');
        demand = res.Arrivals;
        metricData(day, 1, :) = res.Metrics;
    end
    for scenario = 2:scenarioCount
        config = configs(scenario);
        config.Seed = seeds(day);
        % 同一天四种方案共用同一批车
        res = simulate_charger(config, demand, 'metrics');
        metricData(day, scenario, :) = res.Metrics;
    end
end

flatMetrics = reshape(metricData, replications * scenarioCount, metricCount);
runs = [table(repelem(names, replications), repmat(seeds', scenarioCount, 1), ...
    repelem(guns, replications), repelem(limits, replications), ...
    'VariableNames', {'Scenario', 'Seed', 'GunCount', 'LimitKW'}), ...
    array2table(flatMetrics, 'VariableNames', metricNames)];

summaryMat = reshape(mean(metricData, 1, 'omitnan'), scenarioCount, metricCount);
summary = [table(names, guns, limits, repmat(replications, scenarioCount, 1), ...
    'VariableNames', {'Scenario', 'GunCount', 'LimitKW', 'Days'}), ...
    array2table(summaryMat, 'VariableNames', metricNames)];

pairedIdx = [4, 5, 11];
pairedLabels = ["MeanWaitMinutes", "P95WaitMinutes", "CompletedByClose"];
diffRows = numel(pairedIdx) * (scenarioCount - 1);
diffScen = strings(diffRows, 1);
diffMetric = strings(diffRows, 1);
diffNum = zeros(diffRows, 4);
ptr = 0;
for p = 1:numel(pairedIdx)
    vals = metricData(:, :, pairedIdx(p));
    delta = vals(:, 2:end) - vals(:, 1);
    sampleCount = sum(isfinite(delta), 1)';
    change = mean(delta, 1, 'omitnan')';
    halfWidth = 1.96 * std(delta, 0, 1, 'omitnan')' ./ sqrt(sampleCount);
    idx = (ptr + 1):(ptr + scenarioCount - 1);
    diffScen(idx) = names(2:end);
    diffMetric(idx) = pairedLabels(p);
    diffNum(idx, :) = [sampleCount, change, change - halfWidth, change + halfWidth];
    ptr = ptr + scenarioCount - 1;
end
differences = table(diffScen, diffMetric, diffNum(:, 1), diffNum(:, 2), ...
    diffNum(:, 3), diffNum(:, 4), 'VariableNames', ...
    {'Scenario', 'Metric', 'PairedDays', 'ChangeFromBaseline', 'CI95ApproxLow', 'CI95ApproxHigh'});

if ~isfolder(outputDir)
    mkdir(outputDir);
end
write_summary_csv(fullfile(outputDir, 'scenario_summary.csv'), names, guns, limits, replications, summaryMat, metricNames);
write_runs_csv(fullfile(outputDir, 'replications.csv'), names, seeds, guns, limits, flatMetrics, metricNames);
write_diff_csv(fullfile(outputDir, 'paired_differences.csv'), diffScen, diffMetric, diffNum);
write_matrix_csv(fullfile(outputDir, 'baseline_timeline.csv'), ...
    'Hour,QueueCount,ChargingCount,PowerKW', base.Timeline);
write_matrix_csv(fullfile(outputDir, 'baseline_vehicles.csv'), ...
    'ArrivalHour,InitialSOC,TargetSOC,DemandKWh,StartHour,FinishHour,WaitMinutes', base.Vehicles);

disp(summary(:, {'Scenario', 'MeanWaitMinutes', 'P95WaitMinutes', ...
    'CompletedByClose', 'PeakPowerKW'}));
end

function write_summary_csv(path, names, guns, limits, days, mat, metricNames)
fid = fopen(path, 'w', 'n', 'UTF-8');
cleaner = onCleanup(@() fclose(fid));
fprintf(fid, 'Scenario,GunCount,LimitKW,Days,%s\n', strjoin(metricNames, ','));
for i = 1:numel(names)
    fprintf(fid, '%s,%.15g,%.15g,%d', names(i), guns(i), limits(i), days);
    fprintf(fid, ',%.15g', mat(i, :));
    fprintf(fid, '\n');
end
end

function write_runs_csv(path, names, seeds, guns, limits, mat, metricNames)
fid = fopen(path, 'w', 'n', 'UTF-8');
cleaner = onCleanup(@() fclose(fid));
fprintf(fid, 'Scenario,Seed,GunCount,LimitKW,%s\n', strjoin(metricNames, ','));
nDays = numel(seeds);
for s = 1:numel(names)
    offset = (s - 1) * nDays;
    for d = 1:nDays
        fprintf(fid, '%s,%.0f,%.15g,%.15g', names(s), seeds(d), guns(s), limits(s));
        fprintf(fid, ',%.15g', mat(offset + d, :));
        fprintf(fid, '\n');
    end
end
end

function write_diff_csv(path, scen, metric, num)
fid = fopen(path, 'w', 'n', 'UTF-8');
cleaner = onCleanup(@() fclose(fid));
fprintf(fid, 'Scenario,Metric,PairedDays,ChangeFromBaseline,CI95ApproxLow,CI95ApproxHigh\n');
for i = 1:numel(scen)
    fprintf(fid, '%s,%s,%d,%.15g,%.15g,%.15g\n', ...
        scen(i), metric(i), num(i, 1), num(i, 2), num(i, 3), num(i, 4));
end
end

function write_matrix_csv(path, header, mat)
fid = fopen(path, 'w', 'n', 'UTF-8');
cleaner = onCleanup(@() fclose(fid));
fprintf(fid, '%s\n', header);
fmt = [repmat('%.15g,', 1, size(mat, 2) - 1), '%.15g\n'];
fprintf(fid, fmt, mat.');
end

function summary = run_peak_study(outputDir)
% 只改18:00至20:00到达率为8、13、18辆/h
arguments
    outputDir (1, 1) string = fullfile(fileparts(mfilename('fullpath')), 'results')
end
rates = [8; 13; 18];
seeds = 2026:2065;
values = zeros(numel(rates), 5);
for i = 1:numel(rates)
    config = charger_config();
    config.HourlyArrivalRate(19:20) = rates(i);
    daily = zeros(numel(seeds), 5);
    for j = 1:numel(seeds)
        config.Seed = seeds(j);
        res = simulate_charger(config, [], 'metrics');
        m = res.Metrics;
        daily(j, :) = [m(1), m(4), m(5), m(11), m(12)];
    end
    values(i, :) = mean(daily, 1);
end
summary = array2table([rates, values], 'VariableNames', {'PeakRate', 'Arrivals', ...
    'MeanWaitMinutes', 'P95WaitMinutes', 'CompletedByClose', 'QueueAtClose'});
if ~isfolder(outputDir)
    mkdir(outputDir);
end
fid = fopen(fullfile(outputDir, 'peak_rates.csv'), 'w', 'n', 'UTF-8');
cleaner = onCleanup(@() fclose(fid));
fprintf(fid, 'PeakRate,Arrivals,MeanWaitMinutes,P95WaitMinutes,CompletedByClose,QueueAtClose\n');
fprintf(fid, '%.15g,%.15g,%.15g,%.15g,%.15g,%.15g\n', [rates, values].');
end

function export_charger_figures(outputDir)
% 导出基准图和对比图
arguments
    outputDir (1, 1) string = fullfile(fileparts(mfilename('fullpath')), 'results')
end
summary = readtable(fullfile(outputDir, 'scenario_summary.csv'), 'TextType', 'string');
timeline = readtable(fullfile(outputDir, 'baseline_timeline.csv'));
vehicles = readtable(fullfile(outputDir, 'baseline_vehicles.csv'));
base = figure('Visible', 'off', 'Color', 'w', 'Position', [100 100 1050 435]);
layout = tiledlayout(base, 1, 2, 'Padding', 'compact', 'TileSpacing', 'compact');
blue = [0.15 0.36 0.58];
green = [0.00 0.43 0.37];
ax = nexttile(layout);
hold(ax, 'on');
stairs(ax, timeline.Hour, timeline.QueueCount, 'Color', blue, 'LineWidth', 1.4);
stairs(ax, timeline.Hour, timeline.ChargingCount, 'Color', green, 'LineWidth', 1.3);
xline(ax, 24, ':', 'Close', 'HandleVisibility', 'off');
xlim(ax, [0, max(25, timeline.Hour(end))]);
xlabel(ax, 'Time (h)');
ylabel(ax, 'Vehicles');
legend(ax, {'Waiting', 'Charging'}, 'Location', 'northwest');
title(ax, 'Queue and charging concurrency');
grid(ax, 'on');
ax = nexttile(layout);
histogram(ax, vehicles.WaitMinutes(isfinite(vehicles.WaitMinutes)), ...
    'BinWidth', 10, 'FaceColor', green, 'EdgeColor', 'w');
xlabel(ax, 'Waiting time (min)');
ylabel(ax, 'Vehicles');
title(ax, 'Distribution of waiting time');
grid(ax, 'on');
exportgraphics(layout, fullfile(outputDir, 'baseline.png'), 'Resolution', 170);
close(base);

comparison = figure('Visible', 'off', 'Color', 'w', 'Position', [100 100 1050 435]);
layout = tiledlayout(comparison, 1, 2, 'Padding', 'compact', 'TileSpacing', 'compact');
labels = {'Base','More guns','More site kW','Both'};
ax = nexttile(layout);
bar(ax, summary.P95WaitMinutes, 'FaceColor', blue);
xticklabels(ax, labels);
ylabel(ax, 'Minutes');
title(ax, 'Mean daily P95 wait');
grid(ax, 'on');
ax = nexttile(layout);
bar(ax, summary.CompletedByClose, 'FaceColor', green);
xticklabels(ax, labels);
ylabel(ax, 'Vehicles');
title(ax, 'Mean vehicles completed by 24 h');
grid(ax, 'on');
exportgraphics(layout, fullfile(outputDir, 'comparison.png'), 'Resolution', 170);
close(comparison);
end

function verify_charger()
config = charger_config();
config.GunCount = 2;
config.GunPowerKW = 10;
config.SiteLimitKW = 10;
config.BatteryKWh = 10;

% 3车手算例子，第5辆无需充电
demand = table([0; .25; .25; 23.75; 23.85], [0; 0; 0; 0; .5], ...
    repmat(.5, 5, 1), 'VariableNames', {'ArrivalHour', 'InitialSOC', 'TargetSOC'});
result = simulate_charger(config, demand);
assert(max(abs(result.Vehicles.FinishHour(1:4) - [.75; 1.25; 1.5; 24.25])) < 1e-9);
assert(isequal(result.Vehicles.StartHour(1:4), [0; .25; .75; 23.75]));
assert(isequaln(result.Vehicles.WaitMinutes, [0; 0; 30; 0; NaN]));
assert(result.Metrics.CompletedByClose == 3 && result.Metrics.NoChargeNeeded == 1);
assert(result.Metrics.PeakPowerKW == 10 && abs(result.Metrics.EnergyByCloseKWh - 17.5) < 1e-9);
assert(abs(result.Metrics.DrainMinutes - 15) < 1e-9 && result.Metrics.P95WaitMinutes == 30);

% 核对raw、metrics和full结果一致
rawRes = simulate_charger(config, demand, 'raw');
metRes = simulate_charger(config, demand{[5 2 4 1 3], :}, 'metrics');
assert(isequal(rawRes.Timeline, result.Timeline{:, :}));
assert(abs(metRes.Metrics(13) - result.Metrics.EnergyByCloseKWh) < 1e-12);
assert(metRes.Metrics(11) == 3 && metRes.Metrics(3) == 1);

% 24:00恰接枪的不算闭站排队
config.GunCount = 1;
demand = table([23.5; 23.75; 23.875], zeros(3, 1), repmat(.5, 3, 1), ...
    'VariableNames', {'ArrivalHour', 'InitialSOC', 'TargetSOC'});
atClose = simulate_charger(config, demand);
assert(atClose.Vehicles.StartHour(2) == 24 && atClose.Vehicles.StartHour(3) > 24);
assert(atClose.Metrics.QueueAtClose == 1 && ...
    atClose.Metrics.QueueAtClose == atClose.Timeline.QueueCount(atClose.Timeline.Hour == 24));

% 零到达
config.HourlyArrivalRate(:) = 0;
quiet = simulate_charger(config);
assert(height(quiet.Vehicles) == 0 && isnan(quiet.Metrics.P95WaitMinutes));

% 高到达率补抽后仍与逐次mt19937ar一致
burst = charger_config();
burst.HourlyArrivalRate(:) = 80;
burstRes = simulate_charger(burst, [], 'raw');
stream = RandStream('mt19937ar', 'Seed', burst.Seed);
refArr = cell(24, 1);
for h = 1:24
    w = -log(rand(stream)) / 80;
    tmp = zeros(0, 1);
    while w < 1
        tmp(end + 1, 1) = h - 1 + w;
        w = w - log(rand(stream)) / 80;
    end
    refArr{h} = tmp;
end
assert(isequal(burstRes.Vehicles(:, 1), vertcat(refArr{:})));

% 界面按钮和对比检查
window = charger_app("off");
closeWindow = onCleanup(@() delete(window));
metrics = findobj(window, 'Tag', 'MetricsTable');
snapshot = findobj(window, 'Tag', 'Snapshot');
assert(size(metrics.Data, 1) == 1 && size(snapshot.Data, 1) == 1);
baselineRow = metrics.Data(1, 2:end);
seek = findobj(window, 'Tag', 'Hour');
press = @(btn) btn.Callback(btn, []);
press(findobj(window, 'Tag', 'PeakQueue'));
peakHour = seek.Value;
press(findobj(window, 'Tag', 'PrevEvent'));
assert(seek.Value < peakHour);
press(findobj(window, 'Tag', 'NextEvent'));
assert(seek.Value == peakHour && contains(findobj(window, 'Tag', 'RunStatus').String, '到站'));
press(findobj(window, 'Tag', 'CloseTime'));
assert(seek.Value == 24);
assert(strcmp(snapshot.Data{1, 3}, metrics.Data{1, 9}));

press(findobj(window, 'Tag', 'PinBaseline'));
preset = findobj(window, 'Tag', 'ScenarioPreset');
preset.Value = 3;
preset.Callback(preset, []);
runBtn = findobj(window, 'Tag', 'RunSimulation');
runBtn.Callback(runBtn, []);
assert(size(metrics.Data, 1) == 2 && isequal(metrics.Data(2, 2:end), baselineRow));
assert(size(snapshot.Data, 1) == 2);
displayed = str2double(metrics.Data(:, 2:end));
assert(displayed(1, 4) == displayed(2, 4) && ...
    displayed(1, 1) < displayed(2, 1) && displayed(1, 7) > displayed(2, 7));
powerAxis = findobj(window, 'Tag', 'PowerChart');
bars = findobj(findobj(window, 'Tag', 'WaitHistogram'), 'Type', 'histogram');
assert(numel(bars) == 2 && isequal(bars(1).BinEdges, bars(2).BinEdges));
currentPower = findobj(powerAxis, 'DisplayName', '当前');
baselinePower = findobj(powerAxis, 'DisplayName', '基准');
assert(max(currentPower.YData) == displayed(1, 7) && ...
    max(baselinePower.YData) == displayed(2, 7));
disp('Charger simulation and app checks passed.');
end
