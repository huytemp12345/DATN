from django import template

register = template.Library()

@register.filter(name='get_item')
def get_item(dictionary, key):
    """
    Custom filter để lấy value từ dictionary theo key
    Usage: {{ dictionary|get_item:key }}
    """
    if dictionary is None:
        return None
    return dictionary.get(key)

@register.filter(name='to_decimal')
def to_decimal(value):
    """Chuyển số từ dấu phẩy sang dấu chấm để dùng trong input number"""
    if value is None:
        return ''
    return str(value).replace(',', '.')


# import re
# from django import template
#
# register = template.Library()
#
#
# @register.filter
# def parse_schedule_time(schedule):
#     """
#     Parse lịch học và trả về giờ bắt đầu dưới dạng số để sort
#     VD: "Thứ 2, 7:30-9:30" -> 730
#     VD: "Thứ 2, 15:00-17:00" -> 1500
#     """
#     if not schedule:
#         return 9999  # Để các lịch trống xuống cuối
#
#     # Tìm pattern giờ đầu tiên (giờ bắt đầu)
#     pattern = r'(\d{1,2}):(\d{2})'
#     match = re.search(pattern, schedule)
#
#     if match:
#         hour = int(match.group(1))
#         minute = int(match.group(2))
#         return hour * 100 + minute
#
#     return 9999
#
#
# @register.filter
# def get_current_day():
#     """Trả về thứ hiện tại"""
#     from datetime import datetime
#
#     weekday = datetime.now().weekday()
#     days = {
#         0: 'Thứ 2',
#         1: 'Thứ 3',
#         2: 'Thứ 4',
#         3: 'Thứ 5',
#         4: 'Thứ 6',
#         5: 'Thứ 7',
#         6: 'Chủ nhật'
#     }
#     return days.get(weekday, '')