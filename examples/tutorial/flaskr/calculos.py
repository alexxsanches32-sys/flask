from flask import Blueprint, render_template, request

bp = Blueprint('calculos', __name__, url_prefix='/calculos')

def calcular_irpf(salario_bruto):
    if salario_bruto <= 2259.20:
        return 0.0
    elif salario_bruto <= 2826.65:
        return (salario_bruto * 0.075) - 169.44
    elif salario_bruto <= 3751.05:
        return (salario_bruto * 0.15) - 381.44
    elif salario_bruto <= 4664.68:
        return (salario_bruto * 0.225) - 662.77
    else:
        return (salario_bruto * 0.275) - 896.00

def calcular_decimo_terceiro(salario_base, meses_trabalhados):
    meses = max(0, min(12, meses_trabalhados))
    return (salario_base / 12) * meses

@bp.route('/painel', methods=('GET', 'POST'))
def painel():
    resultado_irpf = None
    resultado_rescisao = None

    if request.method == 'POST':
        tipo_calculo = request.form.get('tipo_calculo')

        if tipo_calculo == 'irpf':
            salario = float(request.form.get('salario_bruto', 0))
            desconto = calcular_irpf(salario)
            resultado_irpf = {
                'salario': salario,
                'desconto': round(desconto, 2),
                'liquido': round(salario - desconto, 2)
            }

        elif tipo_calculo == 'rescisao':
            salario = float(request.form.get('salario_base', 0))
            meses = int(request.form.get('meses_trabalhados', 0))
            valor_13 = calcular_decimo_terceiro(salario, meses)
            resultado_rescisao = {
                'salario': salario,
                'meses': meses,
                'valor_13': round(valor_13, 2)
            }

    return render_template(
        'calculos/index.html',
        resultado_irpf=resultado_irpf,
        resultado_rescisao=resultado_rescisao
    )

