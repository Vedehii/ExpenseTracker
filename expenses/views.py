from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, Count
from django.db.models.functions import TruncMonth
from datetime import datetime, timedelta
from .models import Expense, Category
from .forms import UserRegisterForm, ExpenseForm, CategoryForm


def register_view(request):
    """User registration view"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            username = form.cleaned_data.get('username')
            messages.success(request, f'Account created for {username}! You can now log in.')
            return redirect('login')
    else:
        form = UserRegisterForm()
    
    return render(request, 'expenses/register.html', {'form': form})


def login_view(request):
    """User login view"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {username}!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    
    return render(request, 'expenses/login.html')


def logout_view(request):
    """User logout view"""
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('login')


@login_required
def dashboard_view(request):
    """Main dashboard with statistics"""
    # Get current month expenses
    today = datetime.now()
    current_month_start = today.replace(day=1)
    
    expenses = Expense.objects.filter(user=request.user)
    current_month_expenses = expenses.filter(date__gte=current_month_start)
    
    # Calculate statistics
    total_expenses = expenses.aggregate(total=Sum('amount'))['total'] or 0
    monthly_expenses = current_month_expenses.aggregate(total=Sum('amount'))['total'] or 0
    expense_count = expenses.count()
    
    # Get recent expenses
    recent_expenses = expenses[:5]
    
    # Get category breakdown
    category_breakdown = current_month_expenses.values('category__name').annotate(
        total=Sum('amount')
    ).order_by('-total')[:5]
    
    # Get monthly trend (last 6 months)
    six_months_ago = today - timedelta(days=180)
    monthly_trend = expenses.filter(date__gte=six_months_ago).annotate(
        month=TruncMonth('date')
    ).values('month').annotate(
        total=Sum('amount')
    ).order_by('month')
    
    context = {
        'total_expenses': total_expenses,
        'monthly_expenses': monthly_expenses,
        'expense_count': expense_count,
        'recent_expenses': recent_expenses,
        'category_breakdown': category_breakdown,
        'monthly_trend': monthly_trend,
    }
    
    return render(request, 'expenses/dashboard.html', context)


@login_required
def expense_list_view(request):
    """List all expenses"""
    expenses = Expense.objects.filter(user=request.user)
    
    # Filtering
    category_filter = request.GET.get('category')
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')
    
    if category_filter:
        expenses = expenses.filter(category_id=category_filter)
    if date_from:
        expenses = expenses.filter(date__gte=date_from)
    if date_to:
        expenses = expenses.filter(date__lte=date_to)
    
    categories = Category.objects.filter(user=request.user)
    
    context = {
        'expenses': expenses,
        'categories': categories,
        'selected_category': category_filter,
        'date_from': date_from,
        'date_to': date_to,
    }
    
    return render(request, 'expenses/expense_list.html', context)


@login_required
def expense_create_view(request):
    """Create new expense"""
    if request.method == 'POST':
        form = ExpenseForm(request.POST, user=request.user)
        if form.is_valid():
            expense = form.save(commit=False)
            expense.user = request.user
            expense.save()
            messages.success(request, 'Expense added successfully!')
            return redirect('expense_list')
    else:
        form = ExpenseForm(user=request.user)
    
    return render(request, 'expenses/expense_form.html', {'form': form, 'action': 'Add'})


@login_required
def expense_update_view(request, pk):
    """Update existing expense"""
    expense = get_object_or_404(Expense, pk=pk, user=request.user)
    
    if request.method == 'POST':
        form = ExpenseForm(request.POST, instance=expense, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Expense updated successfully!')
            return redirect('expense_list')
    else:
        form = ExpenseForm(instance=expense, user=request.user)
    
    return render(request, 'expenses/expense_form.html', {'form': form, 'action': 'Update'})


@login_required
def expense_delete_view(request, pk):
    """Delete expense"""
    expense = get_object_or_404(Expense, pk=pk, user=request.user)
    
    if request.method == 'POST':
        expense.delete()
        messages.success(request, 'Expense deleted successfully!')
        return redirect('expense_list')
    
    return render(request, 'expenses/expense_confirm_delete.html', {'expense': expense})


@login_required
def category_list_view(request):
    """List all categories"""
    categories = Category.objects.filter(user=request.user)
    return render(request, 'expenses/category_list.html', {'categories': categories})


@login_required
def category_create_view(request):
    """Create new category"""
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            category = form.save(commit=False)
            category.user = request.user
            category.save()
            messages.success(request, 'Category added successfully!')
            return redirect('category_list')
    else:
        form = CategoryForm()
    
    return render(request, 'expenses/category_form.html', {'form': form, 'action': 'Add'})


@login_required
def category_delete_view(request, pk):
    """Delete category"""
    category = get_object_or_404(Category, pk=pk, user=request.user)
    
    if request.method == 'POST':
        category.delete()
        messages.success(request, 'Category deleted successfully!')
        return redirect('category_list')
    
    return render(request, 'expenses/category_confirm_delete.html', {'category': category})
