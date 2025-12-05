from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import RegistrationForm, DepositForm, WithdrawForm
from .models import Account, Transaction
import pandas as pd
from django.http import JsonResponse
from .models import Transaction


def register(request):
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registration successful.')
            return redirect('dashboard')
    else:
        form = RegistrationForm()
    return render(request, 'register.html', {'form': form})


@login_required
def dashboard(request):
    account = Account.objects.get(user=request.user)
    transactions = account.transactions.all()[:10]
    return render(request, 'dashboard.html', {'account': account, 'transactions': transactions})


@login_required
def deposit(request):
    account = Account.objects.get(user=request.user)
    if request.method == 'POST':
        form = DepositForm(request.POST)
        if form.is_valid():
            amount = form.cleaned_data['amount']
            note = form.cleaned_data.get('note', '')
            account.balance += amount
            account.save()
            Transaction.objects.create(account=account, type='DEPOSIT', amount=amount, note=note)
            messages.success(request, f'Deposited {amount}')
            return redirect('dashboard')
    else:
        form = DepositForm()
    return render(request, 'deposit.html', {'form': form, 'account': account})


@login_required
def withdraw(request):
    account = Account.objects.get(user=request.user)
    if request.method == 'POST':
        form = WithdrawForm(request.POST)
        if form.is_valid():
            amount = form.cleaned_data['amount']
            note = form.cleaned_data.get('note', '')
            if amount > account.balance:
                messages.error(request, 'Insufficient funds')
            else:
                account.balance -= amount
                account.save()
                Transaction.objects.create(account=account, type='WITHDRAW', amount=amount, note=note)
                messages.success(request, f'Withdrew {amount}')
                return redirect('dashboard')
    else:
        form = WithdrawForm()
    return render(request, 'withdraw.html', {'form': form, 'account': account})


@login_required
def calculators_home(request):
    return render(request, 'calculators.html')


@login_required
def emi_calculator(request):
    result = None
    if request.method == 'POST':
        try:
            principal = float(request.POST.get('principal', 0))
            annual_rate = float(request.POST.get('annual_rate', 0))
            years = float(request.POST.get('years', 0))
            monthly_rate = annual_rate / 100.0 / 12.0
            periods = int(years * 12)
            if monthly_rate == 0:
                emi = principal / periods
            else:
                emi = principal * (monthly_rate * (1 + monthly_rate) ** periods) / ((1 + monthly_rate) ** periods - 1)
            # Use pandas to produce an amortization schedule
            schedule = []
            bal = principal
            for m in range(1, periods + 1):
                interest = bal * monthly_rate
                principal_paid = emi - interest
                bal = bal - principal_paid
                schedule.append({'month': m, 'emi': round(emi, 2), 'interest': round(interest, 2), 'principal': round(principal_paid, 2), 'balance': round(max(bal, 0), 2)})
            df = pd.DataFrame(schedule)
            total_payment = df['emi'].sum()
            total_interest = df['interest'].sum()
            result = {
                'emi': round(emi, 2),
                'total_payment': round(total_payment, 2),
                'total_interest': round(total_interest, 2),
                'schedule': df.to_dict(orient='records')[:12],
            }
        except Exception as e:
            messages.error(request, f'Error calculating EMI: {e}')
    return render(request, 'emi.html', {'result': result})


@login_required
def sip_calculator(request):
    result = None
    if request.method == 'POST':
        try:
            monthly = float(request.POST.get('monthly', 0))
            annual_rate = float(request.POST.get('annual_rate', 0))
            years = float(request.POST.get('years', 0))
            periods = int(years * 12)
            r = annual_rate / 100.0 / 12.0
            # Future value of SIP (annuity)
            if r == 0:
                fv = monthly * periods
            else:
                fv = monthly * (((1 + r) ** periods - 1) / r) * (1 + r)
            result = {'fv': round(fv, 2)}
        except Exception as e:
            messages.error(request, f'Error calculating SIP: {e}')
    return render(request, 'sip.html', {'result': result})


@login_required
def fd_calculator(request):
    result = None
    if request.method == 'POST':
        try:
            principal = float(request.POST.get('principal', 0))
            annual_rate = float(request.POST.get('annual_rate', 0))
            years = float(request.POST.get('years', 0))
            comp = int(request.POST.get('comp', 1))
            fv = principal * (1 + annual_rate / 100.0 / comp) ** (comp * years)
            result = {'fv': round(fv, 2)}
        except Exception as e:
            messages.error(request, f'Error calculating FD: {e}')
    return render(request, 'fd.html', {'result': result})


@login_required
def rd_calculator(request):
    result = None
    if request.method == 'POST':
        try:
            monthly = float(request.POST.get('monthly', 0))
            annual_rate = float(request.POST.get('annual_rate', 0))
            years = float(request.POST.get('years', 0))
            n = int(years * 12)
            r = annual_rate / 100.0 / 12.0
            # approximate RD future value
            fv = monthly * (((1 + r) ** n - 1) / r)
            result = {'fv': round(fv, 2)}
        except Exception as e:
            messages.error(request, f'Error calculating RD: {e}')
    return render(request, 'rd.html', {'result': result})


@login_required
def retirement_estimator(request):
    result = None
    if request.method == 'POST':
        try:
            current_savings = float(request.POST.get('current_savings', 0))
            monthly_contrib = float(request.POST.get('monthly_contrib', 0))
            annual_rate = float(request.POST.get('annual_rate', 5))
            years = float(request.POST.get('years', 20))
            r = annual_rate / 100.0 / 12.0
            n = int(years * 12)
            # future value
            fv = current_savings * (1 + r) ** n + monthly_contrib * (((1 + r) ** n - 1) / r)
            result = {'fv': round(fv, 2)}
        except Exception as e:
            messages.error(request, f'Error calculating retirement: {e}')
    return render(request, 'retirement.html', {'result': result})


@login_required
def home_loan_eligibility(request):
    result = None
    if request.method == 'POST':
        try:
            monthly_income = float(request.POST.get('monthly_income', 0))
            monthly_obligations = float(request.POST.get('monthly_obligations', 0))
            rate = float(request.POST.get('rate', 7)) / 100.0 / 12.0
            years = int(request.POST.get('years', 20))
            # simple rule: eligible EMI = 50% of disposable income
            disposable = monthly_income - monthly_obligations
            eligible_emi = disposable * 0.5
            result = {'eligible_emi': round(eligible_emi, 2)}
        except Exception as e:
            messages.error(request, f'Error calculating eligibility: {e}')
    return render(request, 'home_eligibility.html', {'result': result})


@login_required
def cc_interest_calculator(request):
    result = None
    if request.method == 'POST':
        try:
            balance = float(request.POST.get('balance', 0))
            annual_rate = float(request.POST.get('annual_rate', 0))
            days = int(request.POST.get('days', 30))
            daily_rate = annual_rate / 100.0 / 365.0
            interest = balance * daily_rate * days
            result = {'interest': round(interest, 2)}
        except Exception as e:
            messages.error(request, f'Error calculating credit card interest: {e}')
    return render(request, 'cc_interest.html', {'result': result})


@login_required
def taxable_income_calculator(request):
    result = None
    if request.method == 'POST':
        try:
            gross = float(request.POST.get('gross', 0))
            deductions = float(request.POST.get('deductions', 0))
            taxable = max(0, gross - deductions)
            # very simplified tax rules: flat 20%
            tax = taxable * 0.2
            result = {'taxable': round(taxable, 2), 'tax': round(tax, 2)}
        except Exception as e:
            messages.error(request, f'Error calculating taxable income: {e}')
    return render(request, 'taxable_income.html', {'result': result})


@login_required
def budget_planner(request):
    result = None
    if request.method == 'POST':
        try:
            income = float(request.POST.get('income', 0))
            housing = float(request.POST.get('housing', 0))
            food = float(request.POST.get('food', 0))
            transport = float(request.POST.get('transport', 0))
            others = float(request.POST.get('others', 0))
            total_expense = housing + food + transport + others
            savings = income - total_expense
            result = {'total_expense': round(total_expense, 2), 'savings': round(savings, 2)}
        except Exception as e:
            messages.error(request, f'Error planning budget: {e}')
    return render(request, 'budget.html', {'result': result})


@login_required
def net_worth_calculator(request):
    result = None
    if request.method == 'POST':
        try:
            assets = float(request.POST.get('assets', 0))
            liabilities = float(request.POST.get('liabilities', 0))
            net = assets - liabilities
            result = {'net': round(net, 2)}
        except Exception as e:
            messages.error(request, f'Error calculating net worth: {e}')
    return render(request, 'networth.html', {'result': result})


@login_required
def transactions_chart_data(request):
    # fetch user's transactions
    qs = Transaction.objects.filter(account__user=request.user).order_by('timestamp')\
         .values('timestamp', 'amount', 'type')
    if not qs:
        return JsonResponse({'labels': [], 'data': []})

    df = pd.DataFrame(list(qs))
    df['timestamp'] = pd.to_datetime(df['timestamp']).dt.date

    # adjust sign based on type: update mapper if your model uses different values
    def signed_amount(row):
        t = str(row['type']).lower()
        return row['amount'] if 'deposit' in t or 'credit' in t else -row['amount']

    df['signed'] = df.apply(signed_amount, axis=1)

    # cumulative balance over time
    agg = df.groupby('timestamp')['signed'].sum().cumsum().reset_index()
    labels = agg['timestamp'].astype(str).tolist()
    data = agg['signed'].tolist()
    return JsonResponse({'labels': labels, 'data': data})
