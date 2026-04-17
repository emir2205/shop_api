from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Category, Product, Review
from .serializers import (
    CategoryDetailSerializer,
    CategoryListSerializer,
    CategoryValidateSerializer,
    ProductDetailSerializer,
    ProductListSerializer,
    ProductValidateSerializer,
    ReviewDetailSerializer,
    ReviewListSerializer,
    ReviewValidateSerializer,
)


class CategoryListAPIView(APIView):
    def get(self, request):
        categories = Category.objects.all()
        data = CategoryListSerializer(categories, many=True).data
        for category_data in data:
            category_data['products_count'] = Product.objects.filter(category_id=category_data['id']).count()
        return Response(data=data, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = CategoryValidateSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(status=status.HTTP_400_BAD_REQUEST,
                            data=serializer.errors)

        category = Category.objects.create(
            name=serializer.validated_data.get('name')
        )
        return Response(status=status.HTTP_201_CREATED,
                        data=CategoryDetailSerializer(category).data)


class CategoryDetailAPIView(APIView):
    def get(self, request, id):
        try:
            category = Category.objects.get(id=id)
        except Category.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)

        data = CategoryDetailSerializer(category, many=False).data
        return Response(data=data)

    def put(self, request, id):
        try:
            category = Category.objects.get(id=id)
        except Category.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)

        serializer = CategoryValidateSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(status=status.HTTP_400_BAD_REQUEST,
                            data=serializer.errors)

        category.name = serializer.validated_data.get('name')
        category.save()
        return Response(status=status.HTTP_201_CREATED,
                        data=CategoryDetailSerializer(category).data)

    def delete(self, request, id):
        try:
            category = Category.objects.get(id=id)
        except Category.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)

        category.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class ProductListAPIView(APIView):
    def get(self, request):
        products = Product.objects.all()
        data = ProductListSerializer(products, many=True).data
        return Response(data=data, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = ProductValidateSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(status=status.HTTP_400_BAD_REQUEST,
                            data=serializer.errors)

        product = Product.objects.create(
            title=serializer.validated_data.get('title'),
            description=serializer.validated_data.get('description'),
            price=serializer.validated_data.get('price'),
            category_id=serializer.validated_data.get('category_id'),
        )
        return Response(status=status.HTTP_201_CREATED,
                        data=ProductDetailSerializer(product).data)


class ProductDetailAPIView(APIView):
    def get(self, request, id):
        try:
            product = Product.objects.get(id=id)
        except Product.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)

        data = ProductDetailSerializer(product, many=False).data
        return Response(data=data)

    def put(self, request, id):
        try:
            product = Product.objects.get(id=id)
        except Product.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)

        serializer = ProductValidateSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(status=status.HTTP_400_BAD_REQUEST,
                            data=serializer.errors)

        product.title = serializer.validated_data.get('title')
        product.description = serializer.validated_data.get('description')
        product.price = serializer.validated_data.get('price')
        product.category_id = serializer.validated_data.get('category_id')
        product.save()
        return Response(status=status.HTTP_201_CREATED,
                        data=ProductDetailSerializer(product).data)

    def delete(self, request, id):
        try:
            product = Product.objects.get(id=id)
        except Product.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)

        product.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class ProductReviewsListAPIView(APIView):
    def get(self, request):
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


class ReviewListAPIView(APIView):
    def get(self, request):
        reviews = Review.objects.all()
        data = ReviewListSerializer(reviews, many=True).data
        return Response(data=data, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = ReviewValidateSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(status=status.HTTP_400_BAD_REQUEST,
                            data=serializer.errors)

        review = Review.objects.create(
            text=serializer.validated_data.get('text'),
            stars=serializer.validated_data.get('stars'),
            product_id=serializer.validated_data.get('product_id'),
        )
        return Response(status=status.HTTP_201_CREATED,
                        data=ReviewDetailSerializer(review).data)


class ReviewDetailAPIView(APIView):
    def get(self, request, id):
        try:
            review = Review.objects.get(id=id)
        except Review.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)

        data = ReviewDetailSerializer(review, many=False).data
        return Response(data=data)

    def put(self, request, id):
        try:
            review = Review.objects.get(id=id)
        except Review.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)

        serializer = ReviewValidateSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(status=status.HTTP_400_BAD_REQUEST,
                            data=serializer.errors)

        review.text = serializer.validated_data.get('text')
        review.stars = serializer.validated_data.get('stars')
        review.product_id = serializer.validated_data.get('product_id')
        review.save()
        return Response(status=status.HTTP_201_CREATED,
                        data=ReviewDetailSerializer(review).data)

    def delete(self, request, id):
        try:
            review = Review.objects.get(id=id)
        except Review.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)

        review.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
