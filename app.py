from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
try:
    from sage.all import *
    import sage.all as sage
    SAGE_AVAILABLE = True
except ImportError:
    # 如果 SageMath 不可用，使用 SymPy 作为后备
    import sympy as sage
    from sympy import symbols, simplify, expand, factor, diff, integrate, plot
    SAGE_AVAILABLE = False
    print("警告: SageMath 未找到，使用 SymPy 作为后备")

import matplotlib
matplotlib.use('Agg')  # 使用非交互式后端
import matplotlib.pyplot as plt
import numpy as np
import io
import base64
import json

app = Flask(__name__)
CORS(app)

# 初始化变量
if SAGE_AVAILABLE:
    x = var('x')
else:
    x = symbols('x')


def validate_expression(expr_str):
    """验证表达式是否有效"""
    try:
        if SAGE_AVAILABLE:
            expr = sage_eval(expr_str, locals={'x': x})
        else:
            expr = sage.sympify(expr_str)
        return True, expr, None
    except Exception as e:
        return False, None, str(e)


def calculate_derivative(expr_str):
    """计算导数"""
    try:
        if SAGE_AVAILABLE:
            expr = sage_eval(expr_str, locals={'x': x})
            derivative = expr.diff(x)
            latex_str = latex(derivative)
        else:
            expr = sage.sympify(expr_str)
            derivative = diff(expr, x)
            latex_str = sage.latex(derivative)
        return True, latex_str, derivative
    except Exception as e:
        return False, str(e), None


def calculate_indefinite_integral(expr_str):
    """计算不定积分，返回多种形式"""
    try:
        if SAGE_AVAILABLE:
            expr = sage_eval(expr_str, locals={'x': x})
            integral = expr.integrate(x)
        else:
            expr = sage.sympify(expr_str)
            integral = integrate(expr, x)
        
        # 获取多种形式
        forms = []
        forms.append({
            'form': 'standard',
            'latex': latex(integral) if SAGE_AVAILABLE else sage.latex(integral),
            'expression': str(integral)
        })
        
        # 尝试简化形式
        try:
            if SAGE_AVAILABLE:
                simplified = integral.simplify_full()
            else:
                simplified = simplify(integral)
            if simplified != integral:
                forms.append({
                    'form': 'simplified',
                    'latex': latex(simplified) if SAGE_AVAILABLE else sage.latex(simplified),
                    'expression': str(simplified)
                })
        except:
            pass
        
        # 尝试展开形式
        try:
            if SAGE_AVAILABLE:
                expanded = integral.expand()
            else:
                expanded = expand(integral)
            if expanded != integral:
                forms.append({
                    'form': 'expanded',
                    'latex': latex(expanded) if SAGE_AVAILABLE else sage.latex(expanded),
                    'expression': str(expanded)
                })
        except:
            pass
        
        # 尝试因式分解形式
        try:
            if SAGE_AVAILABLE:
                factored = integral.factor()
            else:
                factored = factor(integral)
            if factored != integral:
                forms.append({
                    'form': 'factored',
                    'latex': latex(factored) if SAGE_AVAILABLE else sage.latex(factored),
                    'expression': str(factored)
                })
        except:
            pass
        
        return True, forms, None
    except Exception as e:
        return False, None, str(e)


def calculate_definite_integral(expr_str, lower, upper):
    """计算定积分"""
    try:
        if SAGE_AVAILABLE:
            expr = sage_eval(expr_str, locals={'x': x})
            lower_val = sage_eval(str(lower), locals={'x': x})
            upper_val = sage_eval(str(upper), locals={'x': x})
            integral = expr.integrate(x, lower_val, upper_val)
            latex_str = latex(integral)
        else:
            expr = sage.sympify(expr_str)
            lower_val = sage.sympify(lower)
            upper_val = sage.sympify(upper)
            integral = integrate(expr, (x, lower_val, upper_val))
            latex_str = sage.latex(integral)
        
        # 尝试数值计算
        try:
            if SAGE_AVAILABLE:
                numeric_value = float(integral.n())
            else:
                numeric_value = float(integral.evalf())
        except:
            numeric_value = None
        
        return True, {
            'latex': latex_str,
            'expression': str(integral),
            'numeric': numeric_value
        }, None
    except Exception as e:
        return False, None, str(e)


def plot_expression(expr_str, x_range=(-10, 10), y_range=None):
    """绘制表达式图像"""
    try:
        if SAGE_AVAILABLE:
            expr = sage_eval(expr_str, locals={'x': x})
            expr_latex = latex(expr)
        else:
            expr = sage.sympify(expr_str)
            expr_latex = sage.latex(expr)
        
        # 创建图形
        fig, ax = plt.subplots(figsize=(10, 6))
        
        # 生成 x 值（使用 numpy）
        x_vals = np.linspace(x_range[0], x_range[1], 1000)
        
        # 计算 y 值
        y_vals = []
        for x_val in x_vals:
            try:
                if SAGE_AVAILABLE:
                    y_val = expr.substitute(x=x_val)
                    if y_val.is_real() and not y_val.is_infinity():
                        y_vals.append(float(y_val))
                    else:
                        y_vals.append(np.nan)
                else:
                    y_val = expr.subs(x, x_val).evalf()
                    if y_val.is_real and not (y_val == sage.oo or y_val == -sage.oo):
                        y_vals.append(float(y_val))
                    else:
                        y_vals.append(np.nan)
            except:
                y_vals.append(np.nan)
        
        # 过滤无效值并绘制
        y_vals = np.array(y_vals)
        valid_mask = ~np.isnan(y_vals) & ~np.isinf(y_vals)
        
        if np.any(valid_mask):
            x_plot = x_vals[valid_mask]
            y_plot = y_vals[valid_mask]
            
            ax.plot(x_plot, y_plot, 'b-', linewidth=2, label=f'${expr_latex}$')
            ax.axhline(y=0, color='k', linewidth=0.5)
            ax.axvline(x=0, color='k', linewidth=0.5)
            ax.grid(True, alpha=0.3)
            ax.legend()
            ax.set_xlabel('x')
            ax.set_ylabel('y')
            ax.set_title(f'Graph of ${expr_latex}$')
            
            if y_range:
                ax.set_ylim(y_range)
        
        # 转换为 base64
        buf = io.BytesIO()
        plt.savefig(buf, format='png', dpi=100, bbox_inches='tight')
        buf.seek(0)
        img_base64 = base64.b64encode(buf.read()).decode('utf-8')
        plt.close(fig)
        
        return True, img_base64, None
    except Exception as e:
        return False, None, str(e)


@app.route('/')
def index():
    """主页面"""
    return render_template('index.html')


@app.route('/api/validate', methods=['POST'])
def api_validate():
    """验证表达式"""
    data = request.json
    expr_str = data.get('expression', '')
    
    if not expr_str:
        return jsonify({'success': False, 'error': '表达式不能为空'})
    
    is_valid, expr, error = validate_expression(expr_str)
    
    if is_valid:
        latex_str = latex(expr) if SAGE_AVAILABLE else sage.latex(expr)
        return jsonify({
            'success': True,
            'latex': latex_str,
            'expression': str(expr)
        })
    else:
        return jsonify({
            'success': False,
            'error': error or '表达式无效'
        })


@app.route('/api/derivative', methods=['POST'])
def api_derivative():
    """计算导数"""
    data = request.json
    expr_str = data.get('expression', '')
    
    if not expr_str:
        return jsonify({'success': False, 'error': '表达式不能为空'})
    
    success, latex_str, derivative = calculate_derivative(expr_str)
    
    if success:
        return jsonify({
            'success': True,
            'latex': latex_str,
            'expression': str(derivative)
        })
    else:
        return jsonify({
            'success': False,
            'error': latex_str or '计算导数时出错'
        })


@app.route('/api/integral/indefinite', methods=['POST'])
def api_indefinite_integral():
    """计算不定积分"""
    data = request.json
    expr_str = data.get('expression', '')
    
    if not expr_str:
        return jsonify({'success': False, 'error': '表达式不能为空'})
    
    success, forms, error = calculate_indefinite_integral(expr_str)
    
    if success:
        return jsonify({
            'success': True,
            'forms': forms
        })
    else:
        return jsonify({
            'success': False,
            'error': error or '计算不定积分时出错'
        })


@app.route('/api/integral/definite', methods=['POST'])
def api_definite_integral():
    """计算定积分"""
    data = request.json
    expr_str = data.get('expression', '')
    lower = data.get('lower', '0')
    upper = data.get('upper', '1')
    
    if not expr_str:
        return jsonify({'success': False, 'error': '表达式不能为空'})
    
    success, result, error = calculate_definite_integral(expr_str, lower, upper)
    
    if success:
        return jsonify({
            'success': True,
            **result
        })
    else:
        return jsonify({
            'success': False,
            'error': error or '计算定积分时出错'
        })


@app.route('/api/plot', methods=['POST'])
def api_plot():
    """绘制图像"""
    data = request.json
    expr_str = data.get('expression', '')
    x_range = data.get('x_range', [-10, 10])
    y_range = data.get('y_range', None)
    
    if not expr_str:
        return jsonify({'success': False, 'error': '表达式不能为空'})
    
    success, img_base64, error = plot_expression(expr_str, tuple(x_range), y_range)
    
    if success:
        return jsonify({
            'success': True,
            'image': f'data:image/png;base64,{img_base64}'
        })
    else:
        return jsonify({
            'success': False,
            'error': error or '绘制图像时出错'
        })


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5005)
