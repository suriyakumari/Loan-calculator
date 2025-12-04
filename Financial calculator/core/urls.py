from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
    path('', views.dashboard, name='dashboard'),
    path('deposit/', views.deposit, name='deposit'),
    path('withdraw/', views.withdraw, name='withdraw'),
    path('calculators/', views.calculators_home, name='calculators'),
    path('calculators/emi/', views.emi_calculator, name='emi'),
    path('calculators/sip/', views.sip_calculator, name='sip'),
    path('calculators/fd/', views.fd_calculator, name='fd'),
    path('calculators/rd/', views.rd_calculator, name='rd'),
    path('calculators/retirement/', views.retirement_estimator, name='retirement'),
    path('calculators/home-eligibility/', views.home_loan_eligibility, name='home_eligibility'),
    path('calculators/cc-interest/', views.cc_interest_calculator, name='cc_interest'),
    path('calculators/taxable-income/', views.taxable_income_calculator, name='taxable_income'),
    path('calculators/budget/', views.budget_planner, name='budget'),
    path('calculators/net-worth/', views.net_worth_calculator, name='networth'),
]
