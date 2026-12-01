import { useEffect, useState } from 'react'
import { Package } from 'lucide-react'
import { useNavigate } from 'react-router-dom'
import { listProducts } from '../../services/apiBackend/index.js'
import { useAuth } from '../../context/AuthContext.jsx'

function Products() {
  const { isAuthenticated, user } = useAuth()
  const navigate = useNavigate()
  const [products, setProducts] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    let active = true
    listProducts({ pageSize: 4, ordering: 'featured' })
      .then((response) => {
        if (active) setProducts(response.results)
      })
      .catch(() => {
        if (active) setProducts([])
      })
      .finally(() => {
        if (active) setLoading(false)
      })
    return () => { active = false }
  }, [])

  const handleProductClick = (slug) => {
    if (isAuthenticated && user?.role !== 'admin') {
      navigate(`/dashboard/product/${slug}`)
    } else {
      navigate(`/register?next=/dashboard/product/${encodeURIComponent(slug)}`)
    }
  }

  if (loading) {
    return (
      <section className="section products-section" id="products">
        <div className="section-heading section-heading--split">
          <div>
            <span className="eyebrow">Thoughtfully selected</span>
            <h2>Everyday essentials,<br /><em>considered differently.</em></h2>
          </div>
          <p>Explore a growing collection of nutraceutical essentials. Product details and availability will be shared as the collection develops.</p>
        </div>
        <div className="products-grid"><span className="product-card-loading"><Package size={20} /></span></div>
      </section>
    )
  }

  return (
    <section className="section products-section" id="products">
      <div className="section-heading section-heading--split">
        <div>
          <span className="eyebrow">Thoughtfully selected</span>
          <h2>Everyday essentials,<br /><em>considered differently.</em></h2>
        </div>
        <p>Explore a growing collection of nutraceutical essentials. Product details and availability will be shared as the collection develops.</p>
      </div>
      {products.length ? <div className="products-grid">
        {products.map((product) => (
          <article className="product-card" key={product.id} onClick={() => handleProductClick(product.slug)} role="button" tabIndex={0} onKeyDown={(e) => e.key === 'Enter' && handleProductClick(product.slug)}>
            <div className="product-card-media">
              {product.image ? (
                <img src={product.image} alt={product.imageAlt || product.name} className="product-card-image" onError={(e) => { e.currentTarget.style.display = 'none' } } />
              ) : (
                <span className="product-card-image-placeholder"><Package size={24} /></span>
              )}
            </div>
            <div className="product-card-body">
              <h3>{product.name}</h3>
              <p>{product.description}</p>
            </div>
          </article>
        ))}
      </div> : <div className="catalog-unavailable"><h3>Our product catalogue is being prepared.</h3><p>Verified product details and availability will appear here once they are ready.</p></div>}
    </section>
  )
}

export default Products
