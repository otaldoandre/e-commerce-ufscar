from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.contrib.auth.mixins import UserPassesTestMixin
from django.db.models.deletion import ProtectedError
from django.db.models import Q
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from .forms import CategoriaForm, ProdutoForm
from .models import Categoria, Produto


IMAGENS_DEMONSTRACAO = {
    'Caderno universitário': 'catalogo/products/caderno-universitario.jpg',
    'Carregador USB-C': 'catalogo/products/carregador-usb-c.jpg',
    'Fone de ouvido Bluetooth': 'catalogo/products/fone-bluetooth.jpg',
    'Garrafa térmica inox': 'catalogo/products/garrafa-termica.jpg',
    'Kit de canetas esferográficas': 'catalogo/products/kit-canetas.jpg',
    'Luminária de mesa LED': 'catalogo/products/luminaria-led.jpg',
    'Mochila para notebook': 'catalogo/products/mochila-notebook.jpg',
    'Organizador multiuso': 'catalogo/products/organizador-multiuso.jpg',
    'Teclado sem fio': 'catalogo/products/teclado-sem-fio.jpg',
}


class ProdutoListView(ListView):
    model = Produto
    template_name = 'catalogo/produto_list.html'
    context_object_name = 'produtos'
    paginate_by = 12

    def get_queryset(self):
        queryset = Produto.objects.select_related('categoria')
        termo = self.request.GET.get('q', '').strip()
        categoria = self.request.GET.get('categoria', '').strip()
        estoque = self.request.GET.get('estoque', '').strip()
        preco_maximo = self.request.GET.get('preco_maximo', '').strip()

        if termo:
            queryset = queryset.filter(
                Q(nome__icontains=termo) | Q(descricao__icontains=termo)
            )
        if categoria.isdigit():
            queryset = queryset.filter(categoria_id=int(categoria))
        if estoque == 'disponivel':
            queryset = queryset.filter(estoque__gt=0)
        elif estoque == 'esgotado':
            queryset = queryset.filter(estoque=0)
        if preco_maximo:
            try:
                queryset = queryset.filter(preco__lte=Decimal(preco_maximo))
            except InvalidOperation:
                pass
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categorias'] = Categoria.objects.all()
        context['filtros'] = self.request.GET
        for produto in context['produtos']:
            produto.imagem_padrao = None
            if not produto.imagem:
                produto.imagem_padrao = IMAGENS_DEMONSTRACAO.get(produto.nome)
        return context


class AdminCatalogoMixin(UserPassesTestMixin):
    login_url = 'clientes:login'

    def test_func(self):
        return self.request.user.is_authenticated and self.request.user.is_staff


class ProdutoCreateView(AdminCatalogoMixin, CreateView):
    model = Produto
    form_class = ProdutoForm
    template_name = 'catalogo/produto_form.html'
    success_url = reverse_lazy('catalogo:produto_lista')

    def form_valid(self, form):
        messages.success(self.request, 'Produto cadastrado com sucesso.')
        return super().form_valid(form)


class ProdutoUpdateView(AdminCatalogoMixin, UpdateView):
    model = Produto
    form_class = ProdutoForm
    template_name = 'catalogo/produto_form.html'
    success_url = reverse_lazy('catalogo:produto_lista')

    def form_valid(self, form):
        messages.success(self.request, 'Produto atualizado com sucesso.')
        return super().form_valid(form)


class ProdutoDeleteView(AdminCatalogoMixin, DeleteView):
    model = Produto
    template_name = 'catalogo/produto_confirm_delete.html'
    success_url = reverse_lazy('catalogo:produto_lista')

    def form_valid(self, form):
        messages.success(self.request, 'Produto removido com sucesso.')
        return super().form_valid(form)


class CategoriaListView(AdminCatalogoMixin, ListView):
    model = Categoria
    template_name = 'catalogo/categoria_list.html'
    context_object_name = 'categorias'


class CategoriaCreateView(AdminCatalogoMixin, CreateView):
    model = Categoria
    form_class = CategoriaForm
    template_name = 'catalogo/categoria_form.html'
    success_url = reverse_lazy('catalogo:categoria_lista')

    def form_valid(self, form):
        messages.success(self.request, 'Categoria cadastrada com sucesso.')
        return super().form_valid(form)


class CategoriaUpdateView(AdminCatalogoMixin, UpdateView):
    model = Categoria
    form_class = CategoriaForm
    template_name = 'catalogo/categoria_form.html'
    success_url = reverse_lazy('catalogo:categoria_lista')

    def form_valid(self, form):
        messages.success(self.request, 'Categoria atualizada com sucesso.')
        return super().form_valid(form)


class CategoriaDeleteView(AdminCatalogoMixin, DeleteView):
    model = Categoria
    template_name = 'catalogo/categoria_confirm_delete.html'
    success_url = reverse_lazy('catalogo:categoria_lista')

    def form_valid(self, form):
        try:
            response = super().form_valid(form)
        except ProtectedError:
            messages.error(
                self.request,
                'Não é possível remover uma categoria que possui produtos.',
            )
            return redirect(self.success_url)
        messages.success(self.request, 'Categoria removida com sucesso.')
        return response
