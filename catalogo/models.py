from django.core.validators import MinValueValidator
from django.db import models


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


class Categoria(models.Model):
    nome = models.CharField('nome', max_length=100, unique=True)
    descricao = models.TextField('descrição', blank=True)
    criada_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['nome']
        verbose_name = 'categoria'
        verbose_name_plural = 'categorias'

    def __str__(self):
        return self.nome


class Produto(models.Model):
    nome = models.CharField('nome', max_length=200)
    descricao = models.TextField('descrição', blank=True)
    preco = models.DecimalField(
        'preço',
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
    )
    estoque = models.PositiveIntegerField('estoque', default=0)
    imagem = models.ImageField('imagem', upload_to='produtos/', blank=True, null=True)
    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.PROTECT,
        related_name='produtos',
        verbose_name='categoria',
    )
    ativo = models.BooleanField('ativo', default=True)
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['nome']
        verbose_name = 'produto'
        verbose_name_plural = 'produtos'

    def __str__(self):
        return self.nome

    @property
    def imagem_padrao(self):
        """Foto de demonstração (arquivo estático) usada quando não há imagem enviada."""
        if self.imagem:
            return None
        return IMAGENS_DEMONSTRACAO.get(self.nome)
