from django.urls import path
from quanlytour.view.admin import tour, order, user, report, home

urlpatterns = [
    path('tours/', tour.tour_list, name='admin_tour_list'),
    path('tours/catalog/', tour.tour_catalog, name='admin_tour_catalog'),
    path('tours/create/', tour.tour_create, name='admin_tour_create'),
    path('tours/<int:tour_id>/edit/', tour.tour_update, name='admin_tour_update'),
    path('tours/<int:tour_id>/delete/', tour.tour_delete, name='admin_tour_delete'),

    path('orders/', order.order_list, name='admin_order_list'),
    path('orders/create/', order.order_create, name='admin_order_create'),
    path('orders/<int:order_id>/edit/', order.order_update, name='admin_order_update'),
    path('orders/<int:order_id>/delete/', order.order_delete, name='admin_order_delete'),
    path('orders/<int:order_id>/confirm/', order.confirm_order, name='admin_order_confirm'),
    path('orders/<int:order_id>/complete/', order.complete_order, name='admin_order_complete'),
    path('orders/<int:order_id>/cancel/', order.cancel_order, name='admin_order_cancel'),
    path('orders/<int:order_id>/action-details/', order.get_order_action_details, name='admin_order_action_details'),

    path('users/', user.user_list, name='admin_user_list'),
    path('users/create/', user.user_create, name='admin_user_create'),
    path('users/<int:user_id>/edit/', user.user_update, name='admin_user_update'),
    path('users/<int:user_id>/delete/', user.user_delete, name='admin_user_delete'),

    path('reports/', report.report_dashboard, name='admin_report_dashboard'),
    path('', home.admin_home, name='admin_home'),


]
