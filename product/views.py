from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .models import Category, Product, Review
from .serializers import (
    CategoryDetailSerializer,
    CategoryListSerializer,
    ProductDetailSerializer,
    ProductListSerializer,
    ReviewDetailSerializer,
    ReviewListSerializer,
)


@api_view(['GET'])
def category_list_api_view(request):
    categories = Category.objects.all()
    data = CategoryListSerializer(categories, many=True).data
    for category_data in data:
        category_data['products_count'] = Product.objects.filter(category_id=category_data['id']).count()
    return Response(data=data)


@api_view(['GET'])
def category_detail_api_view(request, id):
    try:
        category = Category.objects.get(id=id)
    except Category.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)
    data = CategoryDetailSerializer(category, many=False).data
    return Response(data=data)


@api_view(['GET'])
def product_list_api_view(request):
    products = Product.objects.all()
    data = ProductListSerializer(products, many=True).data
    return Response(data=data)


@api_view(['GET'])
def product_detail_api_view(request, id):
    try:
        product = Product.objects.get(id=id)
    except Product.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)
    data = ProductDetailSerializer(product, many=False).data
    return Response(data=data)


@api_view(['GET'])
def product_reviews_list_api_view(request):
    products = Product.objects.all()
    data = []

    for product in products:
        product_data = ProductDetailSerializer(product, many=False).data
        reviews = Review.objects.filter(product=product)

        reviews_data = []
        stars = []
        for review in reviews:
            reviews_data.append({
                'id': review.id,
                'text': review.text,
                'stars': review.stars,
            })
            stars.append(review.stars)

        product_data['reviews'] = reviews_data
        product_data['rating'] = round(sum(stars) / len(stars), 2) if stars else None
        data.append(product_data)

    return Response(data=data)


@api_view(['GET'])
def review_list_api_view(request):
    reviews = Review.objects.all()
    data = ReviewListSerializer(reviews, many=True).data
    return Response(data=data)


@api_view(['GET'])
def review_detail_api_view(request, id):
    try:
        review = Review.objects.get(id=id)
    except Review.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)
    data = ReviewDetailSerializer(review, many=False).data
    return Response(data=data)
