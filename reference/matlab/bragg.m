% Bragg回折のアニメーション表示
% Programmed by T. Konishi 2017/09/27

% 格子定数
lc = 8;

% 回折条件
d = lc;
lambda = 5;
k = 2*pi/lambda;


theta = pi/6;
theta = asin(lambda / (2*d));
theta = asin(lambda / (4*d));

ld = 2 * d * sin(theta);

% 表示時間
t0 = 0:0.1:80;
isdraw_sum = 0;

% 色定義
bgcolor = [0.95 0.95 0.95];
lightgrey = [0.7 0.7 0.7];
grey = [0.5 0.5 0.5];

% 描画領域
close all
figure('Color', bgcolor);
set(gca, 'Color', bgcolor);
xlim([-15 15]);
ylim([-10 15]);
%axis equal off
axis off
hold on

% パラメーター表示
text(-14, 15, ...
    sprintf('\\theta = %.1f°  \\itd\\rm = %.1f  \\lambda = %.1f', ...
    180 * theta / pi, d, lambda), ...
    'FontSize', 30)

% 結晶面描画
plot([-3*lc 3*lc]', [  0   0]', 'LineWidth', 2, 'Color', lightgrey)
plot([-3*lc 3*lc]', [ -lc  -lc]', ...
    'LineWidth', 2, 'Color', lightgrey)
plot([-3*lc 3*lc]', [-2*lc -2*lc]', ...
    'LineWidth', 2, 'Color', lightgrey)
%plot([0 0]', [-15 15]')

% 光路描画
x_upper = (-3*lc:0.1:3*lc)';
w_upper = reflect_line(x_upper, zeros(length(x_upper),1), 0, theta);
plot(w_upper(:,1), w_upper(:,2), 'LineStyle', '-', 'LineWidth', 2, ...
    'Color', lightgrey)

x_lower = [x_upper; (3*lc:0.1:3*lc+round(ld))']; % 光路差分を補充
w_lower = reflect_line(x_lower, zeros(length(x_lower),1), d, theta);
plot(w_lower(:,1), w_lower(:,2), 'LineStyle', '-', 'LineWidth', 2, ...
    'Color', lightgrey)

% 格子点描画
[lat_x, lat_y] = meshgrid(-3*lc:lc:3*lc, -2*lc:lc:0);
plot(lat_x, lat_y, 'o', ...
    'MarkerSize', 15, ...
    'MarkerEdgeColor', grey, 'MarkerFaceColor', grey)
plot(0, 0, 'o', ...
    'MarkerSize' , 15, 'MarkerEdgeColor', 'r', 'MarkerFaceColor', 'r')

plot(0, -lc, 'o', ...
    'MarkerSize' , 15, 'MarkerEdgeColor', 'b', 'MarkerFaceColor', 'b')

% 波形描画
fh_upper = plot(0, 0, 'LineWidth', 3.5, 'Color', 'r');
fh_lower = plot(0, 0, 'LineWidth', 3.5, 'Color', 'b');
fh_sum   = plot(0, 0, 'LineWidth', 2.0, 'Color', 'g');

pause

% アニメーション表示（逐次）
flag0 = 0; flag1 = 0; flag2 = 0;
for t = t0
    x2_upper = x_upper(x_upper < -3*lc+t);
    y_upper = 1.5 * sin(k * (x2_upper - t) + pi);
    wave_upper = reflect_line(x2_upper, y_upper, 0, theta);
    
    x1a = x_lower(x_lower < -3*lc+t);
    y_lower = 1.5 * sin(k * (x1a - t) + pi);
    wave_lower = reflect_line(x1a, y_lower, d, theta);
    
    x_sum = x2_upper(x2_upper > ld/2);
    y_sum = 1.5 * sin(k * (x_sum - t) + pi) + ...
        1.5 * sin(k * (x_sum + ld - t) + pi);
    wave_sum = reflect_line(x_sum, y_sum, 0, theta);
    
    if ~isempty(wave_upper) && flag0 == 0 && wave_upper(end,1)>0
        pause; flag0 = 1;
    end  
    if ~isempty(wave_lower) && flag1 == 0 && wave_lower(end,1)>0
        pause; flag1 = 1;
    end    
    if flag2 == 0 && t > 28
        pause; flag2 = 1;
    end
    
    if ~isempty(wave_upper)
        set(fh_upper, 'XData', wave_upper(:,1))
        set(fh_upper, 'YData', wave_upper(:,2))
    end
    if ~isempty(wave_lower)
        set(fh_lower, 'XData', wave_lower(:,1))   
        set(fh_lower, 'YData', wave_lower(:,2))
    end
    if ~isempty(wave_sum) && isdraw_sum == 1
        set(fh_sum, 'XData', wave_sum(:,1))   
        set(fh_sum, 'YData', wave_sum(:,2))
    end
    drawnow
    %pause(0.001)
end



%    %% アニメーション表示（連続）
% for t = t0
%     k = 2*pi/lambda;
%     y = sin(k*x_upper - t);
% 
%     wave_upper = reflect_line(x_upper, y, 0, theta); 
%     wave_lower = reflect_line(x_upper, y, d, theta);
%        
%     set(fh_upper, 'XData', wave_upper(:,1))   
%     set(fh_upper, 'YData', wave_upper(:,2))
% 
%     set(fh_lower, 'XData', wave_lower(:,1))   
%     set(fh_lower, 'YData', wave_lower(:,2))
% 
%     drawnow
% end



