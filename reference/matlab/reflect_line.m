function [ wave ] = reflect_line( x, y, depth, theta )
%REFLECT 入射線を x = 0 で反射させる（入射光と反射光の接続を微調整）
% x ... x座標
% y ... y座標
% d ... 深さ
% th ... 入射角

% 微調整パラメーター
p = 3;
q = p/20;

wave = [];

% 回転行列
R_inc = [cos(-theta) sin(-theta); -sin(-theta) cos(-theta)];
R_ref = [cos( theta) sin( theta); -sin( theta) cos( theta)];

% 入射光の範囲インデックス
i_inc  = find(x <= depth * sin(theta) + p);

% 入射光がある場合
if ~isempty(i_inc)
    % 回転後に深さdになるように調整しておく
    y_inc = y - depth * cos(theta);
    w_inc = [x( i_inc) y_inc( i_inc)] * R_inc; 

    wave = w_inc(w_inc(:,1)< q,:);
end

% 反射光の範囲インデックス
i_ref = find(x >= depth * sin(theta) - p);

% 反射光がある場合
if ~isempty(i_ref)
    % 原点へ平行移動しておく
    x_ref = x(i_ref) - depth * sin(theta);
    y_ref = y(i_ref);

    % 回転後、深さdに平行移動
    w_ref = [x_ref y_ref] * R_ref;
    w_ref = [w_ref(:,1) w_ref(:,2) - depth];

    % 入射光と反射光の接続     
    wave = [wave; w_ref(w_ref(:,1) > -q,:)];
end

end

