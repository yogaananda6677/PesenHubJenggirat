package com.pesenhub.jenggirat

import android.view.LayoutInflater
import android.view.View
import android.view.ViewGroup
import android.widget.TextView
import androidx.recyclerview.widget.RecyclerView

class CustomerMenuAdapter(
    private var listMenu: List<MenuKelolaModel>,
    private val onClickMenu: (MenuKelolaModel) -> Unit
) : RecyclerView.Adapter<CustomerMenuAdapter.ViewHolder>() {

    class ViewHolder(view: View) : RecyclerView.ViewHolder(view) {
        val txCategory: TextView = view.findViewById(R.id.txCustMenuCategory)
        val txName: TextView = view.findViewById(R.id.txCustMenuName)
        val txDesc: TextView = view.findViewById(R.id.txCustMenuDesc)
        val txPrice: TextView = view.findViewById(R.id.txCustMenuPrice)
    }

    override fun onCreateViewHolder(parent: ViewGroup, viewType: Int): ViewHolder {
        val v = LayoutInflater.from(parent.context)
            .inflate(R.layout.item_customer_menu, parent, false)
        return ViewHolder(v)
    }

    override fun onBindViewHolder(holder: ViewHolder, position: Int) {
        val item = listMenu[position]
        holder.txCategory.text = item.category
        holder.txName.text = item.name
        holder.txDesc.text = item.description.ifBlank { "Menu favorit Martabak & Terang Bulan Jenggirat" }
        val harga = item.priceForChannel("CUSTOMER_WEB")
        holder.txPrice.text = "Rp " + "%,d".format(harga).replace(',', '.')
        holder.itemView.setOnClickListener { onClickMenu(item) }
    }

    override fun getItemCount(): Int = listMenu.size

    fun updateData(newList: List<MenuKelolaModel>) {
        listMenu = newList
        notifyDataSetChanged()
    }
}
