from django.shortcuts import render, redirect, get_object_or_404
from django.views import View
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.contrib import messages
from .models import Employee
from .forms import EmployeeForm


# Class-Based Views

class EmployeeListView(LoginRequiredMixin, ListView):
    """Display list of all employees"""
    model = Employee
    template_name = 'employees/employee_list.html'
    context_object_name = 'employees'
    paginate_by = 10
    
    def get_queryset(self):
        queryset = Employee.objects.all()
        department = self.request.GET.get('department')
        search = self.request.GET.get('search')
        
        if department:
            queryset = queryset.filter(department=department)
        if search:
            queryset = queryset.filter(
                first_name__icontains=search | last_name__icontains=search
            )
        return queryset.order_by('-created_at')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['departments'] = Employee.DEPARTMENT_CHOICES
        return context


class EmployeeDetailView(LoginRequiredMixin, DetailView):
    """Display details of a single employee"""
    model = Employee
    template_name = 'employees/employee_detail.html'
    context_object_name = 'employee'


class EmployeeCreateView(LoginRequiredMixin, CreateView):
    """Create a new employee"""
    model = Employee
    form_class = EmployeeForm
    template_name = 'employees/employee_form.html'
    success_url = reverse_lazy('employee-list')
    
    def form_valid(self, form):
        messages.success(self.request, 'Employee created successfully!')
        return super().form_valid(form)
    
    def form_invalid(self, form):
        messages.error(self.request, 'Error creating employee. Please check the form.')
        return super().form_invalid(form)


class EmployeeUpdateView(LoginRequiredMixin, UpdateView):
    """Update an existing employee"""
    model = Employee
    form_class = EmployeeForm
    template_name = 'employees/employee_form.html'
    success_url = reverse_lazy('employee-list')
    
    def form_valid(self, form):
        messages.success(self.request, 'Employee updated successfully!')
        return super().form_valid(form)
    
    def form_invalid(self, form):
        messages.error(self.request, 'Error updating employee. Please check the form.')
        return super().form_invalid(form)


class EmployeeDeleteView(LoginRequiredMixin, DeleteView):
    """Delete an employee"""
    model = Employee
    template_name = 'employees/employee_confirm_delete.html'
    success_url = reverse_lazy('employee-list')
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Employee deleted successfully!')
        return super().delete(request, *args, **kwargs)


# Function-Based Views Alternative

def employee_list(request):
    """Display list of employees (function-based view)"""
    employees = Employee.objects.all()
    department = request.GET.get('department')
    search = request.GET.get('search')
    
    if department:
        employees = employees.filter(department=department)
    if search:
        employees = employees.filter(
            first_name__icontains=search | last_name__icontains=search
        )
    
    context = {
        'employees': employees,
        'departments': Employee.DEPARTMENT_CHOICES,
    }
    return render(request, 'employees/employee_list.html', context)


def employee_detail(request, pk):
    """Display employee details (function-based view)"""
    employee = get_object_or_404(Employee, pk=pk)
    return render(request, 'employees/employee_detail.html', {'employee': employee})


def employee_create(request):
    """Create a new employee (function-based view)"""
    if request.method == 'POST':
        form = EmployeeForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Employee created successfully!')
            return redirect('employee-list')
        else:
            messages.error(request, 'Error creating employee.')
    else:
        form = EmployeeForm()
    
    return render(request, 'employees/employee_form.html', {'form': form})


def employee_update(request, pk):
    """Update an employee (function-based view)"""
    employee = get_object_or_404(Employee, pk=pk)
    if request.method == 'POST':
        form = EmployeeForm(request.POST, instance=employee)
        if form.is_valid():
            form.save()
            messages.success(request, 'Employee updated successfully!')
            return redirect('employee-detail', pk=employee.pk)
        else:
            messages.error(request, 'Error updating employee.')
    else:
        form = EmployeeForm(instance=employee)
    
    return render(request, 'employees/employee_form.html', {'form': form, 'employee': employee})


def employee_delete(request, pk):
    """Delete an employee (function-based view)"""
    employee = get_object_or_404(Employee, pk=pk)
    if request.method == 'POST':
        employee.delete()
        messages.success(request, 'Employee deleted successfully!')
        return redirect('employee-list')
    
    return render(request, 'employees/employee_confirm_delete.html', {'employee': employee})