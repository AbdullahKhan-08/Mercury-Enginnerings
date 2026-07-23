from django.urls import path
from . import views

app_name = 'solar'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),

    path('clients/', views.client_list, name='client_list'),
    path('clients/add/', views.client_create, name='client_create'),
    path('clients/<int:pk>/edit/', views.client_update, name='client_update'),
    path('clients/<int:pk>/delete/', views.client_delete, name='client_delete'),

    path('salespersons/', views.salesperson_list, name='salesperson_list'),
    path('salespersons/add/', views.salesperson_create, name='salesperson_create'),
    path('salespersons/<int:pk>/edit/', views.salesperson_update, name='salesperson_update'),
    path('salespersons/<int:pk>/delete/', views.salesperson_delete, name='salesperson_delete'),
    path('projects/', views.project_list, name='project_list'),
    path('projects/add/', views.project_create, name='project_create'),
    path('projects/<int:pk>/edit/', views.project_update, name='project_update'),
    path('projects/<int:pk>/delete/', views.project_delete, name='project_delete'),
    path('import-excel/', views.import_excel, name='import_excel'),
    path('import-excel/template/', views.download_template, name='download_template'),
    path('backups/', views.backups, name='backups'),
    path('backups/download-full/', views.full_backup_download, name='full_backup_download'),
    path('backups/export-ledger/', views.ledger_export, name='ledger_export'),
    path('backups/file/<str:filename>/', views.download_backup_file, name='download_backup_file'),
    path('salespersons/quick-add/', views.salesperson_quick_create, name='salesperson_quick_create'),
    
    
    path('projects/', views.dashboard, name='project_list'),           # temporary
    path('import-excel/', views.dashboard, name='import_excel'),       # temporary
    path('backups/', views.dashboard, name='backups'),                 # temporary
]