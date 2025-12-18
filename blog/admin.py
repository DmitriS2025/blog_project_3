from django.contrib import admin
from .models import Post, Comment, Profile

@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    
    list_display = ('title', 'author', 'created_at', 'is_published', 'get_comments_count')
    
    
    list_filter = ('is_published', 'created_at', 'author')
    
    
    search_fields = ('title', 'content', 'author__username')
    
    
    date_hierarchy = 'created_at'
    
    
    ordering = ('-created_at',)
    
    
    list_editable = ('is_published',)
    
    
    list_per_page = 20
    
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('title', 'content', 'author')
        }),
        ('Дополнительно', {
            'fields': ('image', 'is_published'),
            'classes': ('collapse',)  
        }),
    )

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    
    list_display = ('author', 'post', 'created_at', 'short_text')
    
    
    list_filter = ('created_at', 'author')
    
    
    search_fields = ('text', 'author__username', 'post__title')
    
    
    ordering = ('-created_at',)
    
    
    def short_text(self, obj):
        return obj.text[:50] + '...' if len(obj.text) > 50 else obj.text
    short_text.short_description = 'Текст'

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    
    list_display = ('user', 'website')
    
    
    search_fields = ('user__username', 'bio')
    
    
    fields = ('user', 'bio', 'avatar', 'website')
