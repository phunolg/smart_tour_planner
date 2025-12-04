from __future__ import annotations

import json
from typing import List

from django.db.models import Count, Min, Max
from django.http import JsonResponse
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from quanlytour.models import DatTour, Tour


SUGGESTION_SETS = [
	{"label": "Gợi ý tour hot", "value": "Gợi ý tour hot"},
	{"label": "Giá tour hiện nay?", "value": "Giá tour"},
	{"label": "Cách đặt tour", "value": "Hướng dẫn đặt tour"},
	{"label": "Liên hệ CSKH", "value": "Liên hệ CSKH"},
]


def _format_price(value: float | None) -> str:
	if value is None:
		return "N/A"
	return f"{value:,.0f}".replace(",", ".")


def _build_tour_payload(tours) -> List[dict]:
	payload = []
	for tour in tours:
		payload.append(
			{
				"id": tour.id_tour,
				"name": tour.ten_tour,
				"price": _format_price(tour.gia_tour),
				"start_date": tour.ngay_khoi_hanh.strftime("%d/%m/%Y") if tour.ngay_khoi_hanh else None,
				"duration": tour.so_ngay_di,
				"location": getattr(getattr(tour, "id_dia_diem", None), "ten_dia_diem", None),
				"slots": tour.so_cho_toi_da,
				"url": reverse("chi_tiet_tour", args=[tour.id_tour]),
			}
		)
	return payload


@require_POST
def chatbot_response(request):
	try:
		payload = json.loads(request.body.decode("utf-8"))
	except json.JSONDecodeError:
		return JsonResponse(
			{"messages": ["Xin lỗi, tôi không đọc được tin nhắn này."], "quickReplies": SUGGESTION_SETS},
			status=400,
		)

	message = (payload.get("message") or "").strip()
	if not message:
		return JsonResponse(
			{"messages": ["Bạn có thể nhập câu hỏi để tôi hỗ trợ nhé!"], "quickReplies": SUGGESTION_SETS},
			status=200,
		)

	normalized = message.lower()

	responses: List[str] = []
	actions: List[dict] = []
	quick_replies = SUGGESTION_SETS.copy()
	tours_payload: List[dict] = []

	if any(word in normalized for word in ["xin chào", "hello", "chào", "hi"]):
		responses.append("Xin chào 👋! Tôi là trợ lý Smart Tour, sẵn sàng hỗ trợ bạn tìm và đặt tour phù hợp.")

	if "giá" in normalized or "price" in normalized:
		stats = Tour.objects.aggregate(total=Count("id_tour"), min_price=Min("gia_tour"), max_price=Max("gia_tour"))
		if stats.get("total"):
			responses.append(
				"Hiện tại tour có mức giá dao động từ khoảng {} VNĐ tới {} VNĐ. Bạn có thể lọc tour theo ngân sách mong muốn.".format(
					_format_price(stats.get("min_price")),
					_format_price(stats.get("max_price")),
				)
			)
		else:
			responses.append("Hiện chưa có dữ liệu giá tour. Bạn vui lòng quay lại sau nhé!")

	if any(keyword in normalized for keyword in ["đặt tour", "book", "hướng dẫn", "cách đặt"]):
		responses.append(
			"Để đặt tour bạn đăng nhập tài khoản khách hàng, chọn tour mong muốn và bấm 'Đặt tour ngay'. Sau khi hoàn tất, bạn có thể theo dõi hóa đơn và lịch sử tại mục Tài khoản."
		)
		actions.append({"label": "Đặt tour ngay", "url": reverse("dat_tour")})

	if any(keyword in normalized for keyword in ["liên hệ", "cskh", "hotline", "số điện thoại"]):
		responses.append(
			"Bạn có thể liên hệ CSKH qua hotline 0901 234 567 (8h - 21h hàng ngày) hoặc email support@smarttour.vn để được hỗ trợ nhanh nhất."
		)

	if any(keyword in normalized for keyword in ["đăng nhập", "login", "tài khoản", "đăng ký"]):
		responses.append(
			"Nếu chưa có tài khoản, bạn có thể đăng ký miễn phí. Khi đã đăng nhập, hệ thống sẽ lưu lại thông tin và các lượt đặt tour của bạn."
		)
		actions.extend(
			[
				{"label": "Đăng nhập", "url": reverse("dang_nhap")},
				{"label": "Đăng ký", "url": reverse("dang_ky")},
			]
		)

	if any(keyword in normalized for keyword in ["gợi ý", "tour", "suggest", "recommend", "nên đi", "hot"]):
		upcoming_tours = Tour.objects.order_by("ngay_khoi_hanh", "gia_tour")[:3]
		if upcoming_tours:
			responses.append("Tôi gửi bạn một vài hành trình nổi bật sắp khởi hành:")
			tours_payload = _build_tour_payload(upcoming_tours)
		else:
			responses.append("Hiện chưa có tour phù hợp để gợi ý. Bạn thử tìm lại sau nhé!")

	if any(keyword in normalized for keyword in ["hủy", "hoàn tiền", "refund"]):
		responses.append(
			"Khi cần hủy tour, bạn vào mục Lịch sử đặt tour để yêu cầu hủy hoặc liên hệ trực tiếp CSKH. Tour sẽ được cập nhật trạng thái ngay khi nhân viên xử lý."
		)

	if not responses:
		recent_booking = DatTour.objects.select_related("id_tour").order_by("-ngay_dat").first()
		if recent_booking and recent_booking.id_tour:
			tour = recent_booking.id_tour
			start_date = tour.ngay_khoi_hanh.strftime("%d/%m/%Y") if tour.ngay_khoi_hanh else "sắp tới"
			responses.append(
				f"Hiện có nhiều khách đang quan tâm tới tour {tour.ten_tour} khởi hành {start_date}. Bạn muốn tôi gợi ý thêm không?"
			)
		else:
			responses.append("Bạn có thể hỏi tôi về giá tour, cách đặt tour, lịch trình khởi hành hay liên hệ hỗ trợ nhé!")

	response_payload = {
		"messages": responses,
		"quickReplies": quick_replies,
	}

	if actions:
		unique_actions = []
		seen = set()
		for action in actions:
			label = action.get("label")
			if label and label not in seen:
				unique_actions.append(action)
				seen.add(label)
		response_payload["actions"] = unique_actions

	if tours_payload:
		response_payload["tours"] = tours_payload

	response_payload["generatedAt"] = timezone.now().isoformat()

	return JsonResponse(response_payload)
