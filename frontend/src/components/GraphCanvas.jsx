import { useEffect, useRef } from 'react'
import * as d3 from 'd3'

const NODE_COLORS = {
  Drug:    '#4F6EF7',
  Disease: '#EF4444',
  Gene:    '#22C55E',
  Symptom: '#F59E0B',
}

export default function GraphCanvas({ nodes, edges }) {
  const svgRef = useRef(null)

  useEffect(() => {
    if (!nodes?.length) return

    const el = svgRef.current
    const parent = el.parentElement
    const W = parent.clientWidth
    const H = parent.clientHeight

    // Clear previous render
    d3.select(el).selectAll('*').remove()

    const svg = d3.select(el)
      .attr('width', W)
      .attr('height', H)
      .attr('viewBox', [0, 0, W, H])

    // Zoom container
    const g = svg.append('g')
    
    const zoom = d3.zoom()
      .scaleExtent([0.1, 4])
      .on('zoom', (event) => {
        g.attr('transform', event.transform)
      })

    svg.call(zoom)

    // Arrows
    const defs = svg.append('defs')
    Object.entries(NODE_COLORS).forEach(([type, color]) => {
      defs.append('marker')
        .attr('id', `arrow-${type}`)
        .attr('viewBox', '0 -5 10 10')
        .attr('refX', 22)
        .attr('refY', 0)
        .attr('markerWidth', 6)
        .attr('markerHeight', 6)
        .attr('orient', 'auto')
        .append('path')
        .attr('fill', color)
        .attr('fill-opacity', 0.4)
        .attr('d', 'M0,-5L10,0L0,5')
    })

    // Prepare simulation data
    const links = edges.map(d => ({ ...d }))
    const simulationNodes = nodes.map(d => ({ ...d }))
    const nodeMap = Object.fromEntries(simulationNodes.map(n => [n.id, n]))

    // Simulation setup
    const simulation = d3.forceSimulation(simulationNodes)
      .alphaDecay(0.02)
      .velocityDecay(0.3)
      .force('link', d3.forceLink(links).id(d => d.id).distance(140))
      .force('charge', d3.forceManyBody().strength(-600))
      .force('center', d3.forceCenter(W / 2, H / 2))
      .force('x', d3.forceX(W / 2).strength(0.05))
      .force('y', d3.forceY(H / 2).strength(0.05))
      .force('collision', d3.forceCollide(50))

    // Edges
    const link = g.append('g')
      .selectAll('line')
      .data(links)
      .join('line')
      .attr('stroke', d => NODE_COLORS[nodeMap[d.target]?.type] || '#333')
      .attr('stroke-opacity', 0.2)
      .attr('stroke-width', d => Math.max(1.5, (d.confidence || 0.7) * 3))
      .attr('marker-end', d => `url(#arrow-${nodeMap[d.target]?.type || 'Drug'})`)

    // Edge labels
    const edgeLabel = g.append('g')
      .selectAll('text')
      .data(links)
      .join('text')
      .attr('font-size', 8)
      .attr('fill', '#ffffff15')
      .attr('font-family', 'IBM Plex Mono, monospace')
      .attr('text-anchor', 'middle')
      .attr('dy', -5)
      .text(d => d.relationship)

    // Node groups
    const node = g.append('g')
      .selectAll('g')
      .data(simulationNodes)
      .join('g')
      .call(d3.drag()
        .on('start', dragstarted)
        .on('drag', dragged)
        .on('end', dragended))

    // Node circles
    node.append('circle')
      .attr('r', 16)
      .attr('fill', d => NODE_COLORS[d.type] || '#888')
      .attr('fill-opacity', 0.15)
      .attr('stroke', d => NODE_COLORS[d.type] || '#888')
      .attr('stroke-width', 2)
      .attr('class', 'transition-all duration-300')

    // Inner point
    node.append('circle')
      .attr('r', 3)
      .attr('fill', d => NODE_COLORS[d.type] || '#888')

    // Labels
    node.append('text')
      .attr('dy', 28)
      .attr('text-anchor', 'middle')
      .attr('font-size', 10)
      .attr('fill', '#ffffff60')
      .attr('font-family', 'IBM Plex Sans, sans-serif')
      .attr('font-weight', 400)
      .text(d => d.label.length > 16 ? d.label.slice(0, 15) + '…' : d.label)
      .attr('class', 'pointer-events-none')

    // Simulation tick
    simulation.on('tick', () => {
      link
        .attr('x1', d => d.source.x)
        .attr('y1', d => d.source.y)
        .attr('x2', d => d.target.x)
        .attr('y2', d => d.target.y)

      edgeLabel
        .attr('x', d => (d.source.x + d.target.x) / 2)
        .attr('y', d => (d.source.y + d.target.y) / 2)
        .attr('transform', d => {
          const angle = Math.atan2(d.target.y - d.source.y, d.target.x - d.source.x) * 180 / Math.PI
          const rot = angle > 90 || angle < -90 ? angle + 180 : angle
          return `rotate(${rot}, ${(d.source.x + d.target.x) / 2}, ${(d.source.y + d.target.y) / 2})`
        })

      node.attr('transform', d => `translate(${d.x},${d.y})`)
    })

    function dragstarted(event) {
      if (!event.active) simulation.alphaTarget(0.3).restart()
      event.subject.fx = event.subject.x
      event.subject.fy = event.subject.y
    }

    function dragged(event) {
      event.subject.fx = event.x
      event.subject.fy = event.y
    }

    function dragended(event) {
      if (!event.active) simulation.alphaTarget(0)
      event.subject.fx = null
      event.subject.fy = null
    }

    // Centering on initial load
    setTimeout(() => {
        const bounds = g.node().getBBox()
        const fullWidth = W
        const fullHeight = H
        const width = bounds.width
        const height = bounds.height
        const midX = bounds.x + width / 2
        const midY = bounds.y + height / 2
        if (width === 0 || height === 0) return
        
        const scale = 0.85 / Math.max(width / fullWidth, height / fullHeight)
        const translate = [fullWidth / 2 - scale * midX, fullHeight / 2 - scale * midY]
        
        svg.transition().duration(750).call(
          zoom.transform,
          d3.zoomIdentity.translate(translate[0], translate[1]).scale(scale)
        )
    }, 500)

    return () => simulation.stop()
  }, [nodes, edges])

  return <svg ref={svgRef} className="w-full h-full cursor-grab active:cursor-grabbing" />
}
