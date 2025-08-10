from django.db import models

class Level(models.Model):
    level_id = models.AutoField(primary_key=True)  # ID tự động tăng
    name = models.CharField(max_length=255)


class Course(models.Model):
    id = models.CharField(primary_key=True, max_length=255)  # ID tự động tăng
    level = models.ForeignKey(Level, on_delete=models.CASCADE)  # Cấp độ khóa học
    title = models.CharField(max_length=255)  # Tiêu đề khóa học
    description = models.TextField()  # Mô tả khóa học
    quantity_member = models.IntegerField(default=0)  # Số lượng thành viên đã đăng ký
    info_sections = models.JSONField(default=dict)  # Thông tin chi tiết (danh sách)
    rate = models.CharField(max_length=50, blank=True, null=True)  # Đánh giá sao (VD: "4.5/5")
    number_rating = models.IntegerField(default=0)  # Số lượng đánh giá
    what_you_will_learn = models.JSONField(default=list)  # Danh sách nội dung học được
    skills = models.JSONField(default=list)  # Danh sách kỹ năng đạt được

    def __str__(self):
        return self.id  # Hiển thị tên khóa học trong admin
class Information(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    link = models.URLField(unique=True)
